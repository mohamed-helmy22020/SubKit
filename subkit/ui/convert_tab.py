"""Convert tab widget."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class ConvertTab(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        layout = QVBoxLayout(self)

        crow = QHBoxLayout()
        self.conv_in_label = QLabel("No subtitle selected")
        cbtn = QPushButton("Select Subtitle…")
        cbtn.clicked.connect(main.select_conv_input)
        crow.addWidget(cbtn)
        crow.addWidget(self.conv_in_label, 1)
        layout.addLayout(crow)

        frow = QHBoxLayout()
        frow.addWidget(QLabel("Output format:"))
        self.conv_format = QComboBox()
        self.conv_format.addItems(["srt", "ass", "vtt"])
        self.conv_format.currentTextChanged.connect(main._update_conv_out)
        frow.addWidget(self.conv_format)
        frow.addStretch(1)
        layout.addLayout(frow)

        orow = QHBoxLayout()
        orow.addWidget(QLabel("Output:"))
        self.conv_out = QLineEdit()
        orow.addWidget(self.conv_out, 1)
        cobtn = QPushButton("Browse…")
        cobtn.clicked.connect(main.browse_conv_out)
        orow.addWidget(cobtn)
        layout.addLayout(orow)

        self.conv_btn = QPushButton("Convert")
        self.conv_btn.clicked.connect(main.do_convert)
        layout.addWidget(self.conv_btn)
        layout.addStretch(1)