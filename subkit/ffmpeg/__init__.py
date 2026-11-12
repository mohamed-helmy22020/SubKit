"""ffmpeg helpers for SubKit."""

from .formats import (
    CODEC_EXT,
    FORMAT_CODEC,
    default_extract_dir,
    escape_ffmpeg_path,
    ext_for_codec,
    format_duration,
    safe_name,
)
from .probe import list_subtitles, video_info
from .embed import embed
from .extract import extract, extract_one, planned_extract_paths
from .batch import extract_folder, find_videos
from .convert import convert_subtitle
from .convert_embedded import convert_embedded_subtitles, convert_embedded_folder
from .hwaccel import available_accelerators
from .runner import FFMPEG, FFPROBE, run, probe_json
from .style import build_force_style

__all__ = [
    "CODEC_EXT",
    "FORMAT_CODEC",
    "FFMPEG",
    "FFPROBE",
    "default_extract_dir",
    "escape_ffmpeg_path",
    "ext_for_codec",
    "format_duration",
    "safe_name",
    "video_info",
    "list_subtitles",
    "embed",
    "extract",
    "extract_one",
    "planned_extract_paths",
    "extract_folder",
    "find_videos",
    "convert_subtitle",
    "convert_embedded",
    "convert_embedded_subtitles",
    "convert_embedded_folder",
    "available_accelerators",
    "build_force_style",
    "run",
    "probe_json",
]
# alias
convert_embedded = convert_embedded_subtitles
