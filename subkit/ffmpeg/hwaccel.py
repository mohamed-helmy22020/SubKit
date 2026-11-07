"""Detection of available hardware encoders for ffmpeg."""

from __future__ import annotations

import os
import subprocess

from .runner import FFMPEG


def _encoder_list() -> str:
    try:
        result = subprocess.run(
            [FFMPEG, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
        )
        return (result.stdout or "") + (result.stderr or "")
    except Exception:
        return ""


def available_accelerators() -> list[tuple[str, str]]:
    """Return list of (label, key) for usable burn-in encoders."""
    encoders = _encoder_list()
    options: list[tuple[str, str]] = [("CPU (libx264)", "cpu")]
    if "h264_nvenc" in encoders:
        options.append(("NVIDIA (NVENC)", "nvenc"))
    if "h264_videotoolbox" in encoders:
        options.append(("Apple (VideoToolbox)", "videotoolbox"))
    if "h264_vaapi" in encoders and os.path.exists("/dev/dri/renderD128"):
        options.append(("Intel/AMD (VA-API)", "vaapi"))
    return options