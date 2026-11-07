"""Subtitle embedding (soft mux and burn-in)."""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Optional

from .formats import escape_ffmpeg_path
from .probe import video_info
from .runner import FFMPEG, run
from .style import build_force_style


def embed(
    video: str,
    subtitle: str,
    output: str,
    burn: bool = False,
    language: Optional[str] = None,
    title: Optional[str] = None,
    hw_accel: str = "cpu",
    crf: int = 23,
    style: Optional[dict] = None,
    respect_ass: bool = False,
    on_log: Optional[Callable[[str], None]] = None,
    on_progress: Optional[Callable[[float, Optional[float]], None]] = None,
    cancel_event=None,
) -> int:
    info = video_info(video)
    duration = info.get("duration") or None
    if burn:
        path = escape_ffmpeg_path(subtitle)
        passthrough = respect_ass and subtitle.lower().endswith(".ass")
        if style and not passthrough:
            force = build_force_style(style)
            sub_filter = f"subtitles='{path}':force_style='{force}'"
        else:
            sub_filter = f"subtitles='{path}'"
        hw = (hw_accel or "cpu").lower()
        if hw == "vaapi":
            cmd = [
                FFMPEG, "-y",
                "-vaapi_device", "/dev/dri/renderD128",
                "-i", video,
                "-vf", f"{sub_filter},format=nv12,hwupload",
                "-map", "0:v",
                "-map", "0:a",
                "-c:v", "h264_vaapi",
                "-qp", str(crf),
                "-c:a", "copy",
                output,
            ]
        else:
            cmd = [
                FFMPEG, "-y",
                "-i", video,
                "-vf", sub_filter,
                "-map", "0:v",
                "-map", "0:a",
                "-c:a", "copy",
            ]
            if hw == "nvenc":
                cmd += ["-c:v", "h264_nvenc", "-cq", str(crf)]
            elif hw == "videotoolbox":
                cmd += ["-c:v", "h264_videotoolbox"]
            else:
                cmd += ["-crf", str(crf)]
            cmd.append(output)
    else:
        ext = Path(output).suffix.lower().lstrip(".")
        if ext in {"mp4", "m4v", "mov"}:
            scodec = "mov_text"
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
    code, out = run(cmd, on_log=on_log, on_progress=on_progress, cancel_event=cancel_event, duration=duration)
    if cancel_event is not None and cancel_event.is_set():
        raise RuntimeError("Cancelled")
    if code != 0:
        tail = "\n".join((out or "").strip().splitlines()[-15:])
        raise RuntimeError(f"ffmpeg failed with exit code {code}\nCMD: {' '.join(cmd)}\n{tail}")
    return output