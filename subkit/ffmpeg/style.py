"""ASS force_style builder for burned-in subtitles."""

from __future__ import annotations


def _ass_color(hex_color: str, alpha: int = 0) -> str:
    """Convert #RRGGBB to ASS &HAABBGGRR&."""
    hex_color = (hex_color or "#FFFFFF").strip().lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    if len(hex_color) != 6:
        hex_color = "FFFFFF"
    rr = hex_color[0:2]
    gg = hex_color[2:4]
    bb = hex_color[4:6]
    return f"&H{alpha:02X}{bb}{gg}{rr}&"


def build_force_style(settings: dict) -> str:
    parts = []
    font = settings.get("font")
    if font:
        parts.append(f"FontName={font}")
    size = settings.get("size")
    if size:
        parts.append(f"FontSize={size}")
    color = settings.get("color")
    if color:
        parts.append(f"PrimaryColour={_ass_color(color)}")
    outline_color = settings.get("outline_color")
    if outline_color:
        parts.append(f"OutlineColour={_ass_color(outline_color)}")
    outline = settings.get("outline")
    if outline is not None:
        parts.append(f"Outline={outline}")
    shadow = settings.get("shadow")
    if shadow is not None:
        parts.append(f"Shadow={shadow}")
    box = settings.get("box", False)
    if box:
        parts.append("BorderStyle=3")
        bg = settings.get("bg_color")
        if bg:
            parts.append(f"BackColour={_ass_color(bg, alpha=128)}")
    else:
        parts.append("BorderStyle=1")
    position = settings.get("position", "bottom")
    align = {"bottom": 2, "top": 8, "middle": 5}.get(position, 2)
    parts.append(f"Alignment={align}")
    for key, field in (("margin_l", "MarginL"), ("margin_r", "MarginR"), ("margin_v", "MarginV")):
        val = settings.get(key)
        if val is not None:
            parts.append(f"{field}={val}")
    return ",".join(parts)