"""Low-level ffmpeg/ffprobe subprocess helpers."""

from __future__ import annotations

import json
import re
import subprocess
import threading
from typing import Callable, Optional

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"

_TIME_RE = re.compile(r"time=(\d+):(\d+):(\d+(?:\.\d+)?)")


def run(
    cmd: list[str],
    on_log: Optional[Callable[[str], None]] = None,
    on_progress: Optional[Callable[[float, Optional[float]], None]] = None,
    cancel_event: Optional[threading.Event] = None,
    duration: Optional[float] = None,
) -> tuple[int, str]:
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
            if cancel_event is not None and cancel_event.is_set():
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                return -1, "".join(out_lines)
            out_lines.append(line)
            if on_log:
                on_log(line.rstrip())
            if on_progress:
                m = _TIME_RE.search(line)
                if m:
                    h = int(m.group(1))
                    mm = int(m.group(2))
                    ss = float(m.group(3))
                    current = h * 3600 + mm * 60 + ss
                    on_progress(current, duration)
    proc.wait()
    if cancel_event is not None and cancel_event.is_set():
        return -1, "".join(out_lines)
    return proc.returncode, "".join(out_lines)


def probe_json(path: str) -> dict:
    cmd = [FFPROBE, "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ffprobe failed")
    return json.loads(result.stdout or "{}")