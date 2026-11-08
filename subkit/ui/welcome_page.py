"""Welcome page widget."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from .dnd import paths_from_mime, has_supported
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
        self.main = main
        self.setAcceptDrops(True)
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

        layout.addSpacing(8)
        batch_btn = QPushButton("Batch Extract Folder…")
        batch_btn.setMinimumWidth(200)
        batch_btn.clicked.connect(main.select_batch_folder)
        batch_row = QHBoxLayout()
        batch_row.addStretch(1)
        batch_row.addWidget(batch_btn)
        batch_row.addStretch(1)
        layout.addLayout(batch_row)

        layout.addSpacing(10)
        drop_hint = QLabel("or drag and drop video/subtitle files here")
        drop_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drop_hint.setStyleSheet("color: #94a3b8;")
        layout.addWidget(drop_hint)
        self.continue_btn = QPushButton("Continue with selected video")
        self.continue_btn.setMinimumWidth(200)
        self.continue_btn.setVisible(False)
        self.continue_btn.clicked.connect(main.go_to_work)
        crow = QHBoxLayout()
        crow.addStretch(1)
        crow.addWidget(self.continue_btn)
        crow.addStretch(1)
        layout.addLayout(crow)

        layout.addSpacing(10)
        self.recent_label = QLabel("Recent videos:")
        self.recent_label.setVisible(False)
        layout.addWidget(self.recent_label)
        self.recent_container = QVBoxLayout()
        layout.addLayout(self.recent_container)

        layout.addStretch(2)

    def _set_drag_hover(self, on: bool):
        self.setProperty("dragHover", on)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def dragEnterEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        if has_supported(paths):
            self.main.show_drop_overlay()
            try:
                self.main.statusBar().showMessage("Drop to add video/subtitle files…")
            except Exception:
                pass
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        if has_supported(paths):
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
        try:
            self.main.statusBar().clearMessage()
        except Exception:
            pass
        self.main.handle_dropped_paths(paths, target="embed")
        if paths:
            self.main.log_msg("Dropped: " + ", ".join(paths))
        event.acceptProposedAction()

    def set_recent(self, paths):
        # clear
        while self.recent_container.count():
            item = self.recent_container.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        if not paths:
            self.recent_label.setVisible(False)
            return
        self.recent_label.setVisible(True)
        for p in paths:
            from pathlib import Path
            btn = QPushButton(Path(p).name)
            btn.setToolTip(p)
            btn.clicked.connect(lambda checked=False, path=p: self.main.select_video_path(path))
            self.recent_container.addWidget(btn)