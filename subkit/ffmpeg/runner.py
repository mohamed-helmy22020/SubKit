"""Low-level ffmpeg/ffprobe subprocess helpers."""

from __future__ import annotations

import json
import subprocess
from typing import Callable, Optional

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"


def run(cmd: list[str], on_log: Optional[Callable[[str], None]] = None) -> tuple[int, str]:
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    out_lines = []
    if proc.stdout:
        for line in proc.stdout:
            out_lines.append(line)
            if on_log:
                on_log(line.rstrip())
    proc.wait()
    return proc.returncode, "".join(out_lines)


def probe_json(path: str) -> dict:
    cmd = [FFPROBE, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ffprobe failed")
    return json.loads(result.stdout or "{}")