"""Helpers around ffmpeg/ffprobe for subtitle operations."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Callable, Optional

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"


def _run(cmd: list[str], on_log: Optional[Callable[[str], None]] = None) -> tuple[int, str]:
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    out_lines = []
    if proc.stdout:
        for line in proc.stdout:
            out_lines.append(line)
            if on_log:
                on_log(line.rstrip())
    proc.wait()
    return proc.returncode, "".join(out_lines)


def probe(path: str) -> dict:
    cmd = [
        FFPROBE,
        "-v", "quiet",
        "-print_format", "json",
        "-show_streams",
        "-show_format",
        path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ffprobe failed")
    return json.loads(result.stdout or "{}")


def format_duration(seconds: float) -> str:
    seconds = max(0, int(seconds or 0))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def video_info(path: str) -> dict:
    data = probe(path)
    streams = data.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    fmt = data.get("format", {})
    duration = float(fmt.get("duration") or (vstream.get("duration") if vstream else 0) or 0)
    return {
        "path": path,
        "duration": duration,
        "format": fmt.get("format_name", ""),
        "video_codec": (vstream.get("codec_name") if vstream else ""),
        "width": (vstream.get("width") if vstream else None),
        "height": (vstream.get("height") if vstream else None),
    }


def list_subtitles(path: str) -> list[dict]:
    data = probe(path)
    subs = []
    for s in data.get("streams", []):
        if s.get("codec_type") != "subtitle":
            continue
        tags = s.get("tags", {}) or {}
        subs.append(
            {
                "index": s.get("index"),
                "codec": s.get("codec_name", "unknown"),
                "language": tags.get("language", ""),
                "title": tags.get("title") or tags.get("name") or "",
                "disposition": s.get("disposition", {}) or {},
            }
        )
    return subs


CODEC_EXT = {
    "subrip": "srt",
    "srt": "srt",
    "ass": "ass",
    "ssa": "ass",
    "webvtt": "vtt",
    "vtt": "vtt",
    "mov_text": "srt",
    "hdmv_pgs_subtitle": "sup",
    "pgssub": "sup",
    "dvd_subtitle": "sub",
    "dvb_subtitle": "sub",
    "dvdsub": "sub",
}


def ext_for_codec(codec: str) -> str:
    return CODEC_EXT.get(codec.lower(), "srt")


def default_extract_dir(video_path: str) -> str:
    p = Path(video_path)
    return str(p.parent / p.stem)


def _safe_name(base: str) -> str:
    return re.sub(r"[^\w.\-]+", "_", base).strip("_") or "sub"


def embed(
    video: str,
    subtitle: str,
    output: str,
    burn: bool = False,
    language: Optional[str] = None,
    title: Optional[str] = None,
    on_log: Optional[Callable[[str], None]] = None,
) -> int:
    if burn:
        # Hardcode subtitles into video (re-encodes video).
        cmd = [
            FFMPEG, "-y",
            "-i", video,
            "-vf", f"subtitles={_escape_ffmpeg_path(subtitle)}",
            "-c:a", "copy",
            output,
        ]
    else:
        ext = Path(output).suffix.lower().lstrip(".")
        if ext in {"mp4", "m4v", "mov"}:
            scodec = "mov_text"
        elif ext in {"mkv"}:
            scodec = "copy"
        elif ext in {"webm"}:
            scodec = "webvtt"
        else:
            scodec = "copy"
        cmd = [
            FFMPEG, "-y",
            "-i", video,
            "-i", subtitle,
            "-map", "0",
            "-map", "1",
            "-c:v", "copy",
            "-c:a", "copy",
            "-c:s", scodec,
        ]
        if language:
            cmd += ["-metadata:s:s:0", f"language={language}"]
        if title:
            cmd += ["-metadata:s:s:0", f"title={title}"]
        cmd.append(output)
    code, _ = _run(cmd, on_log)
    return code


def _escape_ffmpeg_path(p: str) -> str:
    # Escape for subtitles filter filename
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


FORMAT_CODEC = {
    "srt": "srt",
    "ass": "ass",
    "vtt": "webvtt",
}


def extract_one(
    video: str,
    stream_index: int,
    codec: str,
    output: str,
    target_format: Optional[str] = None,
    on_log: Optional[Callable[[str], None]] = None,
) -> int:
    if target_format and target_format.lower() in FORMAT_CODEC:
        scodec = FORMAT_CODEC[target_format.lower()]
        cmd = [
            FFMPEG, "-y",
            "-i", video,
            "-map", f"0:{stream_index}",
            "-c:s", scodec,
            output,
        ]
    elif codec.lower() == "mov_text":
        cmd = [
            FFMPEG, "-y",
            "-i", video,
            "-map", f"0:{stream_index}",
            "-c:s", "srt",
            output,
        ]
    else:
        cmd = [
            FFMPEG, "-y",
            "-i", video,
            "-map", f"0:{stream_index}",
            "-c:s", "copy",
            output,
        ]
    code, _ = _run(cmd, on_log)
    return code


def extract(
    video: str,
    selected: list[dict],
    out_dir: str,
    target_format: Optional[str] = None,
    on_log: Optional[Callable[[str], None]] = None,
) -> list[tuple[dict, str, int]]:
    os.makedirs(out_dir, exist_ok=True)
    results = []
    stem = Path(video).stem
    tf = (target_format or "").lower()
    if tf and tf not in ("original", "orig", ""):
        ext = tf
    else:
        tf = None
        ext = None
    for i, sub in enumerate(selected):
        codec = sub.get("codec", "unknown")
        lang = sub.get("language") or f"s{i+1}"
        # determine extension
        if ext:
            use_ext = ext
        elif codec.lower() == "mov_text":
            use_ext = "srt"
        else:
            use_ext = ext_for_codec(codec)
        base = _safe_name(f"{stem}_{lang}")
        out_path = os.path.join(out_dir, f"{base}.{use_ext}")
        counter = 1
        while os.path.exists(out_path):
            out_path = os.path.join(out_dir, f"{base}_{counter}.{use_ext}")
            counter += 1
        code = extract_one(video, sub["index"], codec, out_path, target_format=tf, on_log=on_log)
        results.append((sub, out_path, code))
    return results


def convert_subtitle(
    input_path: str,
    output_path: str,
    on_log: Optional[Callable[[str], None]] = None,
) -> int:
    cmd = [FFMPEG, "-y", "-i", input_path, output_path]
    code, _ = _run(cmd, on_log)
    return code