"""Subtitle embedding (soft mux and burn-in)."""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Optional

from .formats import escape_ffmpeg_path
from .runner import FFMPEG, run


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
        cmd = [
            FFMPEG, "-y",
            "-i", video,
            "-vf", f"subtitles={escape_ffmpeg_path(subtitle)}",
            "-c:a", "copy",
            output,
        ]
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
    code, _ = run(cmd, on_log)
    return code