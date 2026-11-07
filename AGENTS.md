# AGENTS.md — SubKit

## Overview
SubKit is a desktop GUI app (Python + PyQt6) for embedding subtitles into videos and extracting embedded subtitle streams. It wraps `ffmpeg`/`ffprobe`.

## Structure
- `subkit/ffmpeg_tools.py` — all ffmpeg/ffprobe logic: probe, list subtitles, embed, extract.
- `subkit/ui.py` — PyQt6 main window.
- `subkit/main.py`, `subkit/__main__.py` — entry points.
- `run.py` — convenience launcher.
- `install.sh` / `uninstall.sh` — desktop installation scripts (self-contained, venv-based).
- `requirements.txt` — Python deps (PyQt6). System dep: ffmpeg.

## Run
```bash
python3 run.py
# or
python3 -m subkit
```

## Conventions
- Keep ffmpeg calls in `ffmpeg_tools.py`, UI in `ui.py`.
- Long-running ffmpeg work runs in `Worker` (QThread) to keep UI responsive; log via `on_log` callback.
- Default extract output dir = `<video_dir>/<video_stem>/` (folder named after the video, next to it).
- Soft embed by default; "Burn in" checkbox hardcodes via subtitles filter.

## Notes
- Stream indices are global ffprobe stream indices, passed to ffmpeg as `0:<index>`.
- Subtitle title may be stored as `name` tag (mov_text) — handled.
- mov_text extraction converts to SRT automatically.