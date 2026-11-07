# AGENTS.md — SubKit

## Overview
SubKit is a desktop GUI app (Python + PyQt6) for embedding subtitles into videos, extracting embedded subtitle streams, and converting subtitle formats. It wraps `ffmpeg`/`ffprobe`.

## Structure
```
subkit/
├── main.py                 # entry point
├── __main__.py             # python -m subkit
├── ffmpeg/                 # ffmpeg/ffprobe helpers
│   ├── runner.py           # subprocess runner, probe_json
│   ├── formats.py          # codec/ext maps, duration formatting
│   ├── probe.py            # video_info, list_subtitles
│   ├── embed.py            # embed (soft mux / burn-in)
│   ├── extract.py          # extract / extract_one
│   ├── convert.py          # convert_subtitle
│   ├── hwaccel.py          # available_accelerators
│   └── style.py            # build_force_style
├── ui/                     # PyQt6 interface
│   ├── main_window.py      # MainWindow
│   ├── workers.py          # Worker (QThread)
│   ├── welcome_page.py     # WelcomePage
│   ├── embed_tab.py        # EmbedTab
│   ├── extract_tab.py      # ExtractTab
│   ├── convert_tab.py      # ConvertTab
│   └── style_tab.py        # StyleTab
├── ffmpeg_tools.py         # backward-compat shim -> subkit.ffmpeg
└── ui.py                   # removed; package is subkit.ui
```

## Run
```bash
python3 run.py
# or
python3 -m subkit
```

## Install / Uninstall
```bash
./install.sh      # self-contained, venv-based, desktop entry
./uninstall.sh
```

## Conventions
- Keep ffmpeg calls in `subkit/ffmpeg/`, UI in `subkit/ui/`.
- **Split code as small as possible**: one responsibility per module/file; avoid large multi-purpose files. Prefer small, focused modules over big ones.
- When adding a feature, create a new small module rather than appending to an existing large one.
- UI widgets/tabs/pages each live in their own file under `subkit/ui/`.
- ffmpeg operations each live in their own file under `subkit/ffmpeg/`.
- Long-running ffmpeg work runs in `Worker` (QThread) to keep UI responsive; log via `on_log` callback.
- Default extract output dir = `<video_dir>/<video_stem>/` (folder named after the video, next to it).
- Soft embed by default; "Burn in" checkbox hardcodes via subtitles filter.

## Notes
- Stream indices are global ffprobe stream indices, passed to ffmpeg as `0:<index>`.
- Subtitle title may be stored as `name` tag (mov_text) — handled.
- mov_text extraction converts to SRT automatically; target format can be chosen in Extract tab.