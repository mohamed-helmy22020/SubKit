# SubKit

Desktop application to embed subtitles into videos or extract embedded subtitle streams.

## Features

- **Embed** a subtitle file into a video (soft-mux or burn-in).
- **Extract** selected embedded subtitle streams to files.
- **Convert** between SRT, ASS, and VTT subtitle formats.
- Detects and lists all embedded subtitle streams with codec, language, and title.
- Defaults extract output to a folder named after the video, next to the video.
- GUI built with PyQt6; long-running operations stay responsive.

## Requirements

- Python 3.10+
- [PyQt6](https://pypi.org/project/PyQt6/)
- `ffmpeg` and `ffprobe` on `PATH`

## Installation

### Quick install (desktop app)

```bash
git clone <repo-url>
cd SubKit
./install.sh
```

### Build packages

```bash
./build.sh all        # .deb, .rpm, AppImage, and (via wine) .exe
./build.sh ubuntu     # .deb
./build.sh fedora     # .rpm
./build.sh appimage   # AppImage
./build.sh windows    # .exe (run build.bat on Windows)
```

This copies the app to `~/.local/share/subkit`, creates an isolated Python
environment, and registers a desktop entry. Launch it from your app menu or by
running `subkit`. To remove it:

```bash
./uninstall.sh
```

### Manual (run from source)

```bash
git clone <repo-url>
cd SubKit
pip install -r requirements.txt
python3 run.py
```

Install `ffmpeg` (includes `ffprobe`) via your package manager, e.g.:

```bash
# Arch
sudo pacman -S ffmpeg
# Debian/Ubuntu
sudo apt install ffmpeg
# macOS
brew install ffmpeg
```

## Usage

```bash
python3 run.py
# or
python3 -m subkit
```

### Workflow

1. Click **Select Video…** to choose a video file. The app probes it and lists embedded subtitle streams.
2. **Embed section** — choose a subtitle file, set output path (defaults to `<video>_embedded.<ext>`), optionally burn in or set language/title, then click **Embed**.
3. **Extract section** — check the streams to extract, choose an output directory (defaults to `<video_dir>/<video_name>/`), then click **Extract Selected**.

> [!NOTE]
> If no output directory is specified for extraction, SubKit creates a folder named after the video in the same directory as the video and extracts all selected streams there.

## Supported formats

Any container/codec supported by your `ffmpeg` build, including MP4, MKV, AVI, MOV, WebM. Subtitle codecs such as SRT, ASS/SSA, VTT, and mov_text are handled; mov_text streams are converted to SRT on extraction.

## Project structure

```
SubKit/
├── run.py
├── requirements.txt
├── subkit/
│   ├── ffmpeg_tools.py   # ffmpeg/ffprobe logic
│   ├── ui.py             # PyQt6 main window
│   ├── main.py           # entry point
│   └── __main__.py
└── AGENTS.md
```