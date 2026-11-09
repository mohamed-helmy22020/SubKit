"""Embed tab widget."""

from __future__ import annotations

from pathlib import Path

from .. import ffmpeg as ft
from .dnd import paths_from_mime
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class EmbedTab(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        self.setAcceptDrops(True)
        layout = QVBoxLayout(self)

        srow = QHBoxLayout()
        self.sub_label = QLabel("No subtitle selected (optional)")
        sbtn = QPushButton("Select Subtitle…")
        sbtn.clicked.connect(main.select_subtitle)
        srow.addWidget(sbtn)
        srow.addWidget(self.sub_label, 1)
        layout.addLayout(srow)

        orow = QHBoxLayout()
        orow.addWidget(QLabel("Output:"))
        self.embed_out = QLineEdit()
        orow.addWidget(self.embed_out, 1)
        obtn = QPushButton("Browse…")
        obtn.clicked.connect(main.browse_embed_out)
        orow.addWidget(obtn)
        layout.addLayout(orow)

        opts = QHBoxLayout()
        self.burn_check = QCheckBox("Burn in (hardcode)")
        opts.addWidget(self.burn_check)
        opts.addWidget(QLabel("Language:"))
        self.lang_edit = QLineEdit()
        self.lang_edit.setMaximumWidth(80)
        opts.addWidget(self.lang_edit)
        opts.addWidget(QLabel("Title:"))
        self.title_edit = QLineEdit()
        opts.addWidget(self.title_edit, 1)
        layout.addLayout(opts)

        hrow = QHBoxLayout()
        hrow.addWidget(QLabel("Encoder:"))
        self.hw_accel = QComboBox()
        for label, _key in ft.available_accelerators():
            self.hw_accel.addItem(label)
        hrow.addWidget(self.hw_accel, 1)
        layout.addLayout(hrow)

        self.crf_container = QWidget()
        qrow = QHBoxLayout(self.crf_container)
        qrow.setContentsMargins(0, 0, 0, 0)
        qrow.addWidget(QLabel("Quality (CRF, burn only):"))
        self.crf_edit = QLineEdit("23")
        self.crf_edit.setMaximumWidth(60)
        qrow.addWidget(self.crf_edit)
        qrow.addStretch(1)
        layout.addWidget(self.crf_container)
        self.crf_container.setVisible(False)
        self.burn_check.toggled.connect(self.crf_container.setVisible)

        self.embed_btn = QPushButton("Embed")
        self.embed_btn.clicked.connect(main.do_embed)
        layout.addWidget(self.embed_btn)
        layout.addStretch(1)

    def set_subtitle(self, path):
        self.sub_label.setText(path)

    def set_output(self, path):
        self.embed_out.setText(path)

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