"""Batch subtitle extraction for a folder of videos."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Callable, Optional

from .extract import extract_one
from .formats import VIDEO_EXTENSIONS, ext_for_codec, safe_name
from .probe import list_subtitles


def find_videos(folder: str) -> list[str]:
    """Return video files directly inside *folder*, sorted by name."""
    path = Path(folder)
    if not path.is_dir():
        return []
    return sorted(
        str(p)
        for p in path.iterdir()
        if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS
    )


def _output_path(video: str, sub: dict, index: int, out_dir: Path, target_format: Optional[str]) -> str:
    codec = sub.get("codec", "unknown")
    lang = sub.get("language") or f"s{index + 1}"
    tf = (target_format or "").lower()
    if tf in ("", "original", "orig"):
        tf = None
    if tf:
        use_ext = tf
    elif codec.lower() == "mov_text":
        use_ext = "srt"
    else:
        use_ext = ext_for_codec(codec)
    base = safe_name(f"{Path(video).stem}_{lang}")
    out_path = out_dir / f"{base}.{use_ext}"
    counter = 1
    while out_path.exists():
        out_path = out_dir / f"{base}_{counter}.{use_ext}"
        counter += 1
    return str(out_path)


def _wait_if_paused(pause_event, cancel_event) -> bool:
    """Block while paused. Return False when cancelled."""
    while pause_event is not None and pause_event.is_set():
        if cancel_event is not None and cancel_event.is_set():
            return False
        time.sleep(0.1)
    return not (cancel_event is not None and cancel_event.is_set())


def extract_folder(
    folder: str,
    on_log: Optional[Callable[[str], None]] = None,
    on_overall: Optional[Callable[[int, int], None]] = None,
    on_current: Optional[Callable[[float, Optional[float]], None]] = None,
    pause_event=None,
    cancel_event=None,
    target_format: Optional[str] = None,
) -> dict:
    """Extract every subtitle stream from every video in *folder*.

    Output goes to ``<video dir>/subtitles/<video name>/`` for each video.
    Returns a summary dictionary.
    """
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

    processed = 0
    files = 0
    errors = 0
    cancelled = False

    for video_index, video in enumerate(videos):
        if not _wait_if_paused(pause_event, cancel_event):
            cancelled = True
            break

        name = Path(video).name
        log(f"[{video_index + 1}/{total}] {name}")

        try:
            subs = list_subtitles(video)
        except Exception as exc:
            errors += 1
            log(f"  probe failed: {exc}")
            processed += 1
            if on_overall:
                on_overall(processed, total)
            continue

        if not subs:
            log("  no subtitle streams, skipping")
            processed += 1
            if on_overall:
                on_overall(processed, total)
            continue

        out_dir = Path(video).parent / "subtitles" / Path(video).stem
        os.makedirs(out_dir, exist_ok=True)
        log(f"  output: {out_dir}")

        for sub_index, sub in enumerate(subs):
            if not _wait_if_paused(pause_event, cancel_event):
                cancelled = True
                break

            out_path = _output_path(video, sub, sub_index, out_dir, target_format)
            codec = sub.get("codec", "unknown")
            log(f"  extracting stream #{sub['index']} ({codec}) -> {Path(out_path).name}")
            try:
                code = extract_one(
                    video,
                    sub["index"],
                    codec,
                    out_path,
                    target_format=target_format,
                    on_log=on_log,
                    on_progress=on_current,
                    cancel_event=cancel_event,
                )
            except Exception as exc:
                errors += 1
                log(f"  extraction failed: {exc}")
                continue

            if code == 0:
                files += 1
            else:
                # Don't leave partial/broken files behind.
                try:
                    if os.path.exists(out_path):
                        os.remove(out_path)
                except OSError:
                    pass
                if code == -1:
                    cancelled = True
                    break
                errors += 1
                log(f"  ffmpeg exited with code {code}")

        processed += 1
        if on_overall:
            on_overall(processed, total)
        if cancelled:
            break

    if cancelled:
        log("Batch extraction cancelled.")
    else:
        log(f"Finished: {files} subtitle file(s) from {processed} video(s), {errors} error(s).")

    return {
        "videos": total,
        "processed": processed,
        "files": files,
        "errors": errors,
        "cancelled": cancelled,
    }
