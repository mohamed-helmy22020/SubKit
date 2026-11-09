"""Extract tab widget."""

from __future__ import annotations

import tempfile

from .dnd import paths_from_mime
from .subtitle_list import SubtitleListWidget
from .. import ffmpeg as ft
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QVBoxLayout,
    QWidget,
)


class ExtractTab(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        self.setAcceptDrops(True)
        layout = QVBoxLayout(self)

        self.sub_list = SubtitleListWidget(self)
        layout.addWidget(QLabel("Embedded subtitle streams (select or drag out to extract):"))
        layout.addWidget(self.sub_list, 1)

        drow = QHBoxLayout()
        drow.addWidget(QLabel("Output dir:"))
        self.extract_dir = QLineEdit()
        drow.addWidget(self.extract_dir, 1)
        dbtn = QPushButton("Browse…")
        dbtn.clicked.connect(main.browse_extract_dir)
        drow.addWidget(dbtn)
        layout.addLayout(drow)

        frow = QHBoxLayout()
        frow.addWidget(QLabel("Output format:"))
        self.extract_format = QComboBox()
        self.extract_format.addItems(["Original", "srt", "ass", "vtt"])
        frow.addWidget(self.extract_format)
        frow.addStretch(1)
        layout.addLayout(frow)

        self.extract_btn = QPushButton("Extract Selected")
        self.extract_btn.clicked.connect(main.do_extract)
        layout.addWidget(self.extract_btn)

    def extract_for_drag(self, items) -> list[str]:
        """Extract the given list items to temp files and return their paths."""
        if not getattr(self.main, "video_path", None):
            return []
        selected = []
        for item in items:
            sub = item.data(Qt.ItemDataRole.UserRole)
            if sub:
                selected.append(sub)
        if not selected:
            return []

        fmt = self.extract_format.currentText().strip()
        target_format = None if fmt == "Original" else fmt
        out_dir = tempfile.mkdtemp(prefix="subkit-drag-")

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.main.log_msg(f"Extracting {len(selected)} stream(s) for drag…")
            results = ft.extract(
                self.main.video_path,
                selected,
                out_dir,
                target_format=target_format,
                on_log=self.main.log_msg,
            )
        except Exception as exc:
            self.main.log_msg(f"Drag extraction failed: {exc}")
            return []
        finally:
            QApplication.restoreOverrideCursor()

        paths = [path for _sub, path, code in results if code == 0]
        if not paths:
            self.main.log_msg("Drag extraction produced no files.")
        return paths

    def _set_drag_hover(self, on: bool):
        self.setProperty("dragHover", on)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def dragEnterEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        if self.main.can_accept_paths(paths):
            self.main.show_drop_overlay()
            self.main.note_drag_position(self, event.position())
            try:
                self.main.statusBar().showMessage("Drop to add video/subtitle files…")
            except Exception:
                pass
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        if self.main.can_accept_paths(paths):
            if not self.main._drop_overlay.isVisible():
                self.main.show_drop_overlay()
            self.main.note_drag_position(self, event.position())
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        from PyQt6.QtGui import QCursor
        pos = self.main.mapFromGlobal(QCursor.pos())
        if self.main.rect().contains(pos):
            event.accept()
            return
        self.main.hide_drop_overlay()
        try:
            self.main.statusBar().clearMessage()
        except Exception:
            pass
        event.accept()

    def dropEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        self.main.hide_drop_overlay()
        if not self.main.can_accept_paths(paths):
            event.ignore()
            return
        self.main.handle_dropped_paths(paths, target="embed")
        if paths:
            self.main.log_msg("Dropped: " + ", ".join(paths))
        event.acceptProposedAction()