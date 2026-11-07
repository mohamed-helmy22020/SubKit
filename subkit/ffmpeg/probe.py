"""Video probing and subtitle stream listing."""

from __future__ import annotations

from .runner import probe_json


def video_info(path: str) -> dict:
    data = probe_json(path)
    streams = data.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    fmt = data.get("format", {})
    duration = float(fmt.get("duration") or (vstream.get("duration") if vstream else 0) or 0)
    return {
        "path": path,
        "duration": duration,
        "format": fmt.get("format_name", ""),
        "video_codec": (vstream.get("codec_name") if vstream else ""),
        "width": (vstream.get("width") if vstream else None),
        "height": (vstream.get("height") if vstream else None),
    }


def list_subtitles(path: str) -> list[dict]:
    data = probe_json(path)
    subs = []
    for s in data.get("streams", []):
        if s.get("codec_type") != "subtitle":
            continue
        tags = s.get("tags", {}) or {}
        subs.append(
            {
                "index": s.get("index"),
                "codec": s.get("codec_name", "unknown"),
                "language": tags.get("language", ""),
                "title": tags.get("title") or tags.get("name") or "",
                "disposition": s.get("disposition", {}) or {},
            }
        )
    return subs