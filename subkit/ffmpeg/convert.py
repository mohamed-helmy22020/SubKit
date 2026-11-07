"""Subtitle format conversion."""

from __future__ import annotations

from typing import Callable, Optional

from .runner import FFMPEG, run


def convert_subtitle(
    input_path: str,
    output_path: str,
    on_log: Optional[Callable[[str], None]] = None,
    on_progress: Optional[Callable[[float, Optional[float]], None]] = None,
    cancel_event=None,
) -> int:
    cmd = [FFMPEG, "-y", "-i", input_path, output_path]
    code, _ = run(cmd, on_log=on_log, on_progress=on_progress, cancel_event=cancel_event, duration=None)
    return code