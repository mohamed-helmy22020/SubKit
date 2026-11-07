"""Subtitle extraction from videos."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, Optional

from .formats import FORMAT_CODEC, ext_for_codec, safe_name
from .probe import video_info
from .runner import FFMPEG, run


def extract_one(
    video: str,
    stream_index: int,
    codec: str,
    output: str,
    target_format: Optional[str] = None,
    on_log: Optional[Callable[[str], None]] = None,
    on_progress: Optional[Callable[[float, Optional[float]], None]] = None,
    cancel_event=None,
) -> int:
    tf = (target_format or "").lower()
    if tf and tf in FORMAT_CODEC:
        scodec = FORMAT_CODEC[tf]
        cmd = [FFMPEG, "-y", "-i", video, "-map", f"0:{stream_index}", "-c:s", scodec, output]
    elif codec.lower() == "mov_text":
        cmd = [FFMPEG, "-y", "-i", video, "-map", f"0:{stream_index}", "-c:s", "srt", output]
    else:
        cmd = [FFMPEG, "-y", "-i", video, "-map", f"0:{stream_index}", "-c:s", "copy", output]
    duration = video_info(video).get("duration") or None
    code, _ = run(cmd, on_log=on_log, on_progress=on_progress, cancel_event=cancel_event, duration=duration)
    return code


def planned_extract_paths(
    video: str,
    selected: list[dict],
    out_dir: str,
    target_format: Optional[str] = None,
) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    stem = Path(video).stem
    tf = (target_format or "").lower()
    if tf in ("", "original", "orig"):
        tf = None
    for i, sub in enumerate(selected):
        codec = sub.get("codec", "unknown")
        lang = sub.get("language") or f"s{i + 1}"
        if tf:
            use_ext = tf
        elif codec.lower() == "mov_text":
            use_ext = "srt"
        else:
            use_ext = ext_for_codec(codec)
        base = safe_name(f"{stem}_{lang}")
        out_path = os.path.join(out_dir, f"{base}.{use_ext}")
        counter = 1
        while os.path.exists(out_path):
            out_path = os.path.join(out_dir, f"{base}_{counter}.{use_ext}")
            counter += 1
        paths.append(out_path)
    return paths


def extract(
    video: str,
    selected: list[dict],
    out_dir: str,
    target_format: Optional[str] = None,
    on_log: Optional[Callable[[str], None]] = None,
    on_progress: Optional[Callable[[float, Optional[float]], None]] = None,
    cancel_event=None,
) -> list[tuple[dict, str, int]]:
    os.makedirs(out_dir, exist_ok=True)
    results = []
    stem = Path(video).stem
    tf = (target_format or "").lower()
    if tf in ("", "original", "orig"):
        tf = None
    duration = video_info(video).get("duration") or None
    for i, sub in enumerate(selected):
        codec = sub.get("codec", "unknown")
        lang = sub.get("language") or f"s{i + 1}"
        if tf:
            use_ext = tf
        elif codec.lower() == "mov_text":
            use_ext = "srt"
        else:
            use_ext = ext_for_codec(codec)
        base = safe_name(f"{stem}_{lang}")
        out_path = os.path.join(out_dir, f"{base}.{use_ext}")
        counter = 1
        while os.path.exists(out_path):
            out_path = os.path.join(out_dir, f"{base}_{counter}.{use_ext}")
            counter += 1
        code = extract_one(video, sub["index"], codec, out_path, target_format=tf, on_log=on_log, on_progress=on_progress, cancel_event=cancel_event)
        results.append((sub, out_path, code))
    return results