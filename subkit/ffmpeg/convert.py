"""Subtitle format conversion."""

from __future__ import annotations

from typing import Callable, Optional

from .runner import FFMPEG, run


def convert_subtitle(
    input_path: str,
    output_path: str,
    on_log: Optional[Callable[[str], None]] = None,
) -> int:
    cmd = [FFMPEG, "-y", "-i", input_path, output_path]
    code, _ = run(cmd, on_log)
    return code