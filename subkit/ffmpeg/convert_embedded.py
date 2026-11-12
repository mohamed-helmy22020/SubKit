"""Convert embedded subtitle streams inside a video (remux)."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Callable, Optional

from .batch import find_videos
from .formats import FORMAT_CODEC
from .probe import video_info
from .runner import FFMPEG, run


def _scodec(target_format: str) -> str:
    tf = (target_format or "").lower().lstrip(".")
    return FORMAT_CODEC.get(tf, tf or "srt")


def convert_embedded_subtitles(
    video: str,
    output: str,
    target_format: str = "srt",
    on_log: Optional[Callable[[str], None]] = None,
    on_progress: Optional[Callable[[float, Optional[float]], None]] = None,
    cancel_event=None,
) -> str:
    scodec = _scodec(target_format)
    cmd = [
        FFMPEG, "-y",
        "-i", video,
        "-map", "0",
        "-c:v", "copy",
        "-c:a", "copy",
        "-c:s", scodec,
        output,
    ]
    duration = video_info(video).get("duration") or None

    code, out = run(cmd, on_log=on_log, on_progress=on_progress, cancel_event=cancel_event, duration=duration)
    if cancel_event is not None and cancel_event.is_set():
        raise RuntimeError("Cancelled")
    if code != 0:
        tail = "\n".join((out or "").strip().splitlines()[-15:])
        raise RuntimeError(f"ffmpeg failed with exit code {code}\n{tail}")
    return output


def convert_embedded_folder(
    folder: str,
    target_format: str = "srt",
    output_dir: Optional[str] = None,
    on_log: Optional[Callable[[str], None]] = None,
    on_overall: Optional[Callable[[int, int], None]] = None,
    on_current: Optional[Callable[[float, Optional[float]], None]] = None,
    pause_event=None,
    cancel_event=None,
) -> dict:
    def log(msg: str):
        if on_log:
            on_log(msg)

    videos = find_videos(folder)
    total = len(videos)
    if total == 0:
        log(f"No video files found in {folder}")
        if on_overall:
            on_overall(0, 0)
        return {"videos": 0, "processed": 0, "files": 0, "errors": 0, "cancelled": False}

    log(f"Found {total} video file(s) in {folder}")
    if on_overall:
        on_overall(0, total)

    out_root = Path(output_dir) if output_dir else (Path(folder) / "converted")
    os.makedirs(out_root, exist_ok=True)

    processed = 0
    files = 0
    errors = 0
    cancelled = False

    for video_index, video in enumerate(videos):
        if pause_event is not None and pause_event.is_set():
            while pause_event.is_set():
                if cancel_event is not None and cancel_event.is_set():
                    cancelled = True
                    break
                time.sleep(0.1)
            if cancelled:
                break
        if cancel_event is not None and cancel_event.is_set():
            cancelled = True
            break

        name = Path(video).name
        log(f"[{video_index + 1}/{total}] {name}")

        out_path = out_root / f"{Path(video).stem}_converted.mkv"
        counter = 1
        while out_path.exists():
            out_path = out_root / f"{Path(video).stem}_converted_{counter}.mkv"
            counter += 1

        try:
            convert_embedded_subtitles(
                video,
                str(out_path),
                target_format=target_format,
                on_log=on_log,
                on_progress=on_current,
                cancel_event=cancel_event,
            )
            files += 1
            log(f"  -> {out_path.name}")
        except Exception as exc:
            errors += 1
            log(f"  conversion failed: {exc}")
            try:
                if os.path.exists(out_path):
                    os.remove(out_path)
            except OSError:
                pass
            if cancel_event is not None and cancel_event.is_set():
                cancelled = True
                break

        processed += 1
        if on_overall:
            on_overall(processed, total)
        if cancelled:
            break

    if cancelled:
        log("Batch conversion cancelled.")
    else:
        log(f"Finished: {files} video(s) converted, {errors} error(s).")

    return {
        "videos": total,
        "processed": processed,
        "files": files,
        "errors": errors,
        "cancelled": cancelled,
    }
