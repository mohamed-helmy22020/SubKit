"""Drag-and-drop helpers for SubKit."""

from __future__ import annotations

from pathlib import Path

from ..ffmpeg.formats import SUBTITLE_EXTENSIONS, VIDEO_EXTENSIONS


def is_video_file(path: str) -> bool:
    return Path(path).suffix.lower() in VIDEO_EXTENSIONS


def is_subtitle_file(path: str) -> bool:
    return Path(path).suffix.lower() in SUBTITLE_EXTENSIONS


def is_folder(path: str) -> bool:
    return Path(path).is_dir()


def paths_from_mime(mime) -> list[str]:
    if not mime.hasUrls():
        return []
    out = []
    for url in mime.urls():
        if url.isLocalFile():
            out.append(url.toLocalFile())
    return out


def has_supported(paths) -> bool:
    return any(
        is_video_file(p) or is_subtitle_file(p) or is_folder(p) for p in paths
    )


# Backward/alternative names
is_video = is_video_file
is_subtitle = is_subtitle_file
VIDEO_EXTS = VIDEO_EXTENSIONS
SUBTITLE_EXTS = SUBTITLE_EXTENSIONS
