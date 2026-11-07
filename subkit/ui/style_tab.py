"""Styling tab for burned-in subtitles."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class StyleTab(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        layout = QVBoxLayout(self)

        row = QHBoxLayout()
        row.addWidget(QLabel("Font:"))
        self.font_combo = QComboBox()
        self.font_combo.addItems(["Arial", "DejaVu Sans", "Liberation Sans", "Tahoma"])
        row.addWidget(self.font_combo, 1)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("Font size:"))
        self.size_spin = QSpinBox()
        self.size_spin.setRange(8, 72)
        self.size_spin.setValue(24)
        row.addWidget(self.size_spin)
        row.addStretch(1)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("Text color (#RRGGBB):"))
        self.color_edit = QLineEdit("#FFFFFF")
        row.addWidget(self.color_edit, 1)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("Outline color:"))
        self.outline_color_edit = QLineEdit("#000000")
        row.addWidget(self.outline_color_edit, 1)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("Outline width:"))
        self.outline_spin = QSpinBox()
        self.outline_spin.setRange(0, 6)
        self.outline_spin.setValue(2)
        row.addWidget(self.outline_spin)
        row.addStretch(1)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("Shadow:"))
        self.shadow_spin = QSpinBox()
        self.shadow_spin.setRange(0, 6)
        self.shadow_spin.setValue(1)
        row.addWidget(self.shadow_spin)
        row.addStretch(1)
        layout.addLayout(row)

        self.box_check = QCheckBox("Background box")
        layout.addWidget(self.box_check)

        row = QHBoxLayout()
        row.addWidget(QLabel("Background color:"))
        self.bg_color_edit = QLineEdit("#000000")
        row.addWidget(self.bg_color_edit, 1)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("Position:"))
        self.position_combo = QComboBox()
        self.position_combo.addItems(["bottom", "top", "middle"])
        row.addWidget(self.position_combo, 1)
        layout.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("Margins L/R/V:"))
        self.margin_l = QSpinBox()
        self.margin_l.setRange(0, 200)
        self.margin_l.setValue(20)
        row.addWidget(self.margin_l)
        self.margin_r = QSpinBox()
        self.margin_r.setRange(0, 200)
        self.margin_r.setValue(20)
        row.addWidget(self.margin_r)
        self.margin_v = QSpinBox()
        self.margin_v.setRange(0, 200)
        self.margin_v.setValue(30)
        row.addWidget(self.margin_v)
        row.addStretch(1)
        layout.addLayout(row)

        self.respect_ass_check = QCheckBox("Respect ASS file's own styling (passthrough)")
        self.respect_ass_check.setChecked(True)
        layout.addWidget(self.respect_ass_check)

        layout.addStretch(1)

    def get_style(self) -> dict:
        return {
            "font": self.font_combo.currentText(),
            "size": self.size_spin.value(),
            "color": self.color_edit.text().strip(),
            "outline_color": self.outline_color_edit.text().strip(),
            "outline": self.outline_spin.value(),
            "shadow": self.shadow_spin.value(),
            "box": self.box_check.isChecked(),
            "bg_color": self.bg_color_edit.text().strip(),
            "position": self.position_combo.currentText(),
            "margin_l": self.margin_l.value(),
            "margin_r": self.margin_r.value(),
            "margin_v": self.margin_v.value(),
        }

    def respect_ass(self) -> bool:
        return self.respect_ass_check.isChecked()