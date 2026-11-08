"""Compatibility shim: drag-and-drop helpers."""

from .ui.dnd import *  # noqa: F401,F403
from .ui import dnd as _dnd

is_video_file = _dnd.is_video_file
is_subtitle_file = _dnd.is_subtitle_file
paths_from_mime = _dnd.paths_from_mime
has_supported = _dnd.has_supported
VIDEO_EXTENSIONS = _dnd.VIDEO_EXTENSIONS
SUBTITLE_EXTENSIONS = _dnd.SUBTITLE_EXTENSIONS