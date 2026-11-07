"""Extract tab widget."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QComboBox,
    QVBoxLayout,
    QWidget,
)


class ExtractTab(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        layout = QVBoxLayout(self)

        self.sub_list = QListWidget()
        self.sub_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        layout.addWidget(QLabel("Embedded subtitle streams (select to extract):"))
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