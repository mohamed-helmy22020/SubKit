# Design System — SubKit

## Overview
SubKit uses a modern dark theme with an indigo/violet accent. The UI is built with PyQt6 and styled via Qt Style Sheets (QSS).

## Color palette

| Token | Hex | Usage |
|---|---|---|
| Background | `#0f172a` → `#1e1b4b` (gradient) | Main window background |
| Surface | `#1e293b` | Inputs, tabs pane, progress track |
| Border | `#334155` | Input/tab borders |
| Primary | `#6366f1` | Buttons, selected tab, progress chunk |
| Primary hover | `#818cf8` | Button hover, focus border |
| Primary pressed | `#4f46e5` | Button pressed |
| Text | `#f1f5f9` | Primary text |
| Muted text | `#94a3b8` / `#cbd5e1` | Secondary labels, unselected tabs |
| Disabled | `#334155` / `#64748b` | Disabled buttons |
| Accent text | `#a5b4fc` | Group box titles |

## Typography
- Title: 32px bold.
- Body: default Qt font.
- Buttons: 600 weight.

## Components
- **Buttons**: rounded (10px), no border, indigo fill, hover/pressed states, disabled style.
- **Inputs** (`QLineEdit`, `QTextEdit`, `QListWidget`): dark surface, rounded 8px, focus border indigo.
- **Tabs**: rounded top corners; selected tab indigo, others slate.
- **Progress bar**: indeterminate supported, indigo chunk.
- **Cards/panels**: subtle borders, rounded corners.

## Layout
- Welcome screen: centered icon (128px), title, subtitle, and a centered "Select Video…" button.
- Work screen: top bar (back button + video name), info line, tabbed Embed/Extract panels, progress bar, log area.

## Icon
- Subtitle-themed: video frame with "CC" and subtitle lines. Stored as `assets/icon.svg` plus PNGs in `assets/icons/`.

## Screens
- **Welcome**: centered 128px icon, title, subtitle, centered "Select Video…" button.
- **Work**: top bar (back button + video name), info line, tabs (Embed / Extract / Convert / Logs), progress bar with ETA and Cancel button, log area.