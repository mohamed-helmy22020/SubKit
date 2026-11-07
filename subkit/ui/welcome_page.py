"""Welcome page widget."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class WelcomePage(QWidget):
    def __init__(self, main):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addStretch(1)

        icon_label = QLabel()
        icon_path = main._icon_path()
        if icon_path and icon_path.exists():
            pix = QPixmap(str(icon_path))
            if not pix.isNull():
                icon_label.setPixmap(
                    pix.scaled(128, 128, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                )
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        title = QLabel("SubKit")
        title.setStyleSheet("font-size: 32px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Embed or extract subtitles in videos")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(20)
        sel_btn = QPushButton("Select Video…")
        sel_btn.setMinimumWidth(200)
        sel_btn.clicked.connect(main.select_video)
        brow = QHBoxLayout()
        brow.addStretch(1)
        brow.addWidget(sel_btn)
        brow.addStretch(1)
        layout.addLayout(brow)

        layout.addStretch(2)