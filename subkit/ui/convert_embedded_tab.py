"""Convert embedded subtitles tab widget."""

from __future__ import annotations

from .dnd import paths_from_mime
from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class ConvertEmbeddedTab(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        self.setAcceptDrops(True)
        layout = QVBoxLayout(self)

        crow = QHBoxLayout()
        crow.addWidget(QLabel("Convert embedded subtitle streams of the loaded video to a chosen format."))
        layout.addLayout(crow)

        frow = QHBoxLayout()
        frow.addWidget(QLabel("Target format:"))
        self.conv_format = QComboBox()
        self.conv_format.addItems(["srt", "ass", "vtt"])
        frow.addWidget(self.conv_format)
        frow.addStretch(1)
        layout.addLayout(frow)

        orow = QHBoxLayout()
        orow.addWidget(QLabel("Output video:"))
        self.conv_out = QLineEdit()
        orow.addWidget(self.conv_out, 1)
        cobtn = QPushButton("Browse…")
        cobtn.clicked.connect(main.browse_convert_embedded_out)
        orow.addWidget(cobtn)
        layout.addLayout(orow)

        self.conv_btn = QPushButton("Convert Embedded Subtitles")
        self.conv_btn.clicked.connect(main.do_convert_embedded)
        layout.addWidget(self.conv_btn)
        layout.addStretch(1)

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
