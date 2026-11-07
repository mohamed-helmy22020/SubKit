# SubKit

Desktop app to embed subtitles into videos or extract embedded subtitle streams.

## Requirements
- Python 3.10+
- PyQt6 (`pip install -r requirements.txt`)
- ffmpeg + ffprobe on PATH

## Run
```bash
python3 run.py
```

## Features
- Select a video first; app probes and lists embedded subtitle streams.
- **Embed**: pick a subtitle file (optional), choose output path, soft-mux or burn-in.
- **Extract**: select which embedded streams to extract; choose output dir (defaults to `<video_dir>/<video_name>/`).