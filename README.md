<!-- prettier-ignore -->
<div align="center">

<img src="./assets/icons/256x256.png" alt="SubKit logo" height="96" />

# SubKit

**Embed, extract, and convert subtitles — without the ffmpeg command line.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-2B7B78?style=flat-square)](https://www.riverbankcomputing.com/software/pyqt/)
[![ffmpeg](https://img.shields.io/badge/ffmpeg-required-2b8a3d?style=flat-square&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows-4f46e5?style=flat-square)](#installation)

⭐ If you like this project, star it on GitHub!

[Features](#features) • [Screenshots](#screenshots) • [Installation](#installation) • [Usage](#usage) • [Project structure](#project-structure)

![SubKit work screen with the Embed tab open](./docs/images/embed.png)

</div>

SubKit is a desktop app that puts a simple PyQt6 interface in front of `ffmpeg` and `ffprobe`. Load a video to add a subtitle file as a selectable track, burn subtitles into the picture, pull embedded tracks back out as files, convert subtitle formats, or process a whole folder in a batch. Jobs run in a background thread, so the window stays responsive with live progress, ETA, logs, and a cancel button.

## Features

- **Soft embed** — mux SRT/ASS/VTT into a video as a selectable subtitle track, with optional language and title metadata. Video and audio streams are copied untouched.
- **Burn in** — hardcode subtitles with configurable font, size, colors, outline, shadow, position, and margins, plus a quality (CRF) setting. Hardware encoding via NVENC, VideoToolbox, or VA-API is detected automatically, with a CPU fallback.
- **Extract** — list every embedded subtitle stream with codec, language, and title; select the ones to export and keep the original format or convert to SRT, ASS, or VTT. Streams can also be dragged out of the list to export them directly.
- **Convert** — convert standalone subtitle files between SRT, ASS, and VTT.
- **Convert embedded** — rewrite all embedded subtitle streams in a video to SRT, ASS, or VTT in a single pass.
- **Batch processing** — point SubKit at a folder to extract or convert embedded subtitles from every video, with overall and per-video progress, pause/continue, and logs.
- **Drag and drop** — drop videos or subtitle files anywhere in the window; drop a folder on the welcome screen to start a batch run. The last three videos are remembered for quick access.
- **Sensible defaults** — output paths are prefilled next to the source file, and cancelled jobs remove partial outputs.

## Screenshots

<table>
  <tr>
    <td><img src="./docs/images/welcome.png" alt="Welcome screen" width="420" /></td>
    <td><img src="./docs/images/extract.png" alt="Extract tab" width="420" /></td>
  </tr>
  <tr>
    <td><img src="./docs/images/batch.png" alt="Batch extract screen" width="420" /></td>
    <td><img src="./docs/images/style.png" alt="Style tab" width="420" /></td>
  </tr>
</table>

## Requirements

- Python 3.10 or newer
- [PyQt6](https://pypi.org/project/PyQt6/)
- `ffmpeg` and `ffprobe` installed and available on `PATH` (`ffprobe` ships with ffmpeg)

> [!NOTE]
> SubKit is a thin wrapper around ffmpeg: any container, codec, or subtitle format your ffmpeg build supports will work. Formats missing from your build can usually be enabled by installing a full ffmpeg package.

## Installation

### Quick install (Linux)

```bash
git clone https://github.com/mohamed-helmy22020/SubKit.git
cd SubKit
./install.sh
```

The installer checks for Python and ffmpeg, copies the app to `~/.local/share/subkit`, creates an isolated virtual environment, installs icons, and registers a desktop entry. Launch it from your application menu or by running `subkit` (make sure `~/.local/bin` is on your `PATH`). To remove it, run `./uninstall.sh`.

### Run from source

```bash
git clone https://github.com/mohamed-helmy22020/SubKit.git
cd SubKit
pip install -r requirements.txt
python3 run.py
```

Install ffmpeg with your package manager if it is not already present:

```bash
sudo pacman -S ffmpeg          # Arch
sudo apt install ffmpeg        # Debian / Ubuntu
sudo dnf install ffmpeg        # Fedora
brew install ffmpeg            # macOS
```

### Build a package

```bash
./build.sh all        # .deb, .rpm, AppImage, and (via wine) .exe
./build.sh ubuntu     # .deb
./build.sh fedora     # .rpm
./build.sh appimage   # AppImage
./build.sh windows    # .exe (use build.bat on Windows)
```

## Usage

Start the app with `python3 run.py` (or `python3 -m subkit`), then select a video or drop one onto the welcome screen. SubKit probes the file and opens a work screen with tabs for each operation.

### Embed a subtitle file

1. Open the **Embed** tab and click **Select Subtitle…** (or drop the subtitle file onto the window).
2. Check the prefilled output path — by default it is `<video_stem>_embedded<video_ext>` next to the video.
3. Optionally set a language code and a title for the subtitle track.
4. Leave **Burn in (hardcode)** unchecked to mux a selectable track, or enable it to render the subtitles into the video. When burning in, choose an encoder and a quality (CRF, default 23).
5. Click **Embed**.

> [!TIP]
> Use the **Style** tab to adjust burned-in subtitle appearance. ASS files keep their own styling by default ("Respect ASS file's own styling"); turn that off to apply the Style tab settings instead.

### Extract embedded subtitles

1. Open the **Extract** tab and check the streams you want in the list.
2. Choose an output format: **Original**, `srt`, `ass`, or `vtt`.
3. Confirm the output directory and click **Extract Selected**.

> [!NOTE]
> With no output directory set, SubKit creates a folder named after the video next to it (`<video_dir>/<video_stem>/`) and writes the subtitle files there. MP4 `mov_text` streams are converted to SRT automatically, since raw mov_text is not a standalone file format.

### Convert subtitles

- **Convert** — pick a standalone subtitle file, choose `srt`, `ass`, or `vtt`, then click **Convert**. The output path defaults to the input name with the new extension.
- **Convert Embedded** — with a video loaded, choose a target format and an output video (default `<video_stem>_converted.mkv`), then click **Convert Embedded Subtitles**.

### Batch extract or convert

1. Click **Batch Extract Folder…** on the welcome screen, or drop a folder onto the window.
2. Choose the operation (**Extract subtitles** or **Convert embedded subtitles**) and a target format.
3. Click **Start**. Use **Stop** / **Continue** to pause and resume, and watch per-video and overall progress.

For batch extraction, each video's subtitles are written to `<video_dir>/subtitles/<video_stem>/`. Batch conversion writes converted videos next to the originals.

> [!IMPORTANT]
> Long-running operations show a progress bar with an ETA and a **Cancel** button. Cancelling deletes the output file so you never keep a half-written video or subtitle.

## Supported formats

| Item | Support |
| --- | --- |
| Video containers | Anything supported by your ffmpeg build (MP4, MKV, AVI, MOV, WebM, TS, and more) |
| Subtitle input files | `.srt`, `.ass`, `.ssa`, `.vtt`, `.sub`, `.idx`, `.sup`, `.txt` |
| Subtitle output formats | SRT, ASS, VTT (extracted streams can also keep their original format) |
| Soft-embed codec | `mov_text` for MP4/M4V/MOV, WebVTT for WebM, copied as-is for MKV and others |
| Burn-in styling | Font, size, text/outline/background colors, outline, shadow, position, margins |

## Project structure

```
SubKit/
├── run.py                    # launcher
├── requirements.txt
├── assets/                   # application icon (SVG + PNG sizes)
├── docs/images/              # screenshots
├── subkit/
│   ├── main.py               # entry point
│   ├── ffmpeg/               # one module per ffmpeg operation
│   └── ui/                   # pages, tabs, and background workers
├── install.sh / uninstall.sh
└── build.sh / build.bat
```

### Troubleshooting

<details>
<summary><strong>"ffmpeg not found" or probe errors</strong></summary>

Install ffmpeg and make sure `ffmpeg` and `ffprobe` are on your `PATH`. Verify with `ffmpeg -version` and `ffprobe -version` in a terminal, then restart SubKit.

</details>

<details>
<summary><strong>No subtitle streams appear for a video</strong></summary>

The file has no embedded subtitle tracks yet. Use the **Embed** tab to add one first, or drop a separate subtitle file onto the window.

</details>

<details>
<summary><strong>Burned-in subtitles look wrong or glyphs are missing</strong></summary>

Install fonts for the language you are rendering, then pick an available font in the **Style** tab. For ASS subtitles with custom styling, keep **Respect ASS file's own styling** enabled.

</details>
