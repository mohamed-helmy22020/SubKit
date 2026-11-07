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
    code, out = run(cmd, on_log=on_log, on_progress=on_progress, cancel_event=cancel_event, duration=None)
    if cancel_event is not None and cancel_event.is_set():
        raise RuntimeError("Cancelled")
    if code != 0:
        tail = "\n".join((out or "").strip().splitlines()[-15:])
        raise RuntimeError(f"ffmpeg failed with exit code {code}\n{tail}")
    return output_path