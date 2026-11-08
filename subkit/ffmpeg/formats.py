"""Subtitle format/codec helpers."""

from __future__ import annotations

import os
import re
from pathlib import Path

VIDEO_EXTENSIONS = {
    ".mp4", ".mkv", ".avi", ".mov", ".webm", ".m4v", ".ts", ".m2ts",
    ".mts", ".mpg", ".mpeg", ".wmv", ".flv", ".ogv",
}

SUBTITLE_EXTENSIONS = {
    ".srt", ".ass", ".ssa", ".vtt", ".sub", ".idx", ".sup", ".txt",
}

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

FORMAT_CODEC = {
    "srt": "srt",
    "ass": "ass",
    "vtt": "webvtt",
}


def ext_for_codec(codec: str) -> str:
    return CODEC_EXT.get(codec.lower(), "srt")


def format_duration(seconds: float) -> str:
    seconds = max(0, int(seconds or 0))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def default_extract_dir(video_path: str) -> str:
    p = Path(video_path)
    return str(p.parent / p.stem)


def safe_name(base: str) -> str:
    return re.sub(r"[^\w.\-]+", "_", base).strip("_") or "sub"


def escape_ffmpeg_path(p: str) -> str:
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")