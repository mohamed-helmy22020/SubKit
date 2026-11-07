"""Embed tab widget."""

from __future__ import annotations

from pathlib import Path

from .. import ffmpeg as ft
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