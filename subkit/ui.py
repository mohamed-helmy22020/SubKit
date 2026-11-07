"""PyQt6 GUI for SubKit."""

from __future__ import annotations

import os
from pathlib import Path

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStackedWidget,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QCheckBox,
    QComboBox,
)

from . import ffmpeg_tools as ft


class Worker(QThread):
    log = pyqtSignal(str)
    finished = pyqtSignal(object)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            res = self.fn(*self.args, on_log=self.log.emit, **self.kwargs)
            self.finished.emit(("ok", res))
        except Exception as e:
            self.finished.emit(("err", str(e)))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SubKit - Subtitle Embed / Extract")
        self.resize(820, 640)

        self.video_path: str | None = None
        self.subs: list[dict] = []
        self.worker: Worker | None = None

        central = QWidget()
        self.setCentralWidget(central)
        central.setObjectName("central")
        root = QVBoxLayout(central)

        self.setStyleSheet(
            """
            QWidget#central { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #0f172a, stop:1 #1e1b4b); color: #f1f5f9; }
            QLabel { color: #f1f5f9; }
            QPushButton {
                background: #6366f1;
                color: #ffffff;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
            }
            QPushButton:hover { background: #818cf8; }
            QPushButton:pressed { background: #4f46e5; }
            QPushButton:disabled { background: #334155; color: #64748b; }
            QLineEdit, QTextEdit, QListWidget {
                background: #1e293b;
                color: #f1f5f9;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 6px;
            }
            QLineEdit:focus, QTextEdit:focus, QListWidget:focus { border: 1px solid #818cf8; }
            QTabWidget::pane { border: 1px solid #334155; border-radius: 8px; background: #1e293b; }
            QTabBar::tab {
                background: #334155;
                color: #cbd5e1;
                padding: 8px 16px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 4px;
            }
            QTabBar::tab:selected { background: #6366f1; color: #ffffff; }
            QProgressBar {
                background: #1e293b;
                border: 1px solid #334155;
                border-radius: 6px;
                text-align: center;
                color: #f1f5f9;
            }
            QProgressBar::chunk { background: #6366f1; border-radius: 5px; }
            QCheckBox { color: #f1f5f9; }
            QGroupBox { border: 1px solid #334155; border-radius: 8px; margin-top: 8px; padding: 8px; }
            QGroupBox::title { color: #a5b4fc; }
            """
        )

        self.stack = QStackedWidget()
        root.addWidget(self.stack, 1)

        # ---- Welcome page ----
        welcome = QWidget()
        wl = QVBoxLayout(welcome)
        wl.addStretch(1)

        icon_label = QLabel()
        icon_path = self._icon_path()
        if icon_path and icon_path.exists():
            pix = QPixmap(str(icon_path))
            if not pix.isNull():
                icon_label.setPixmap(pix.scaled(128, 128, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(icon_label)

        title = QLabel("SubKit")
        title.setStyleSheet("font-size: 32px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(title)

        subtitle = QLabel("Embed or extract subtitles in videos")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(subtitle)

        wl.addSpacing(20)
        sel_btn = QPushButton("Select Video…")
        sel_btn.setMinimumWidth(200)
        sel_btn.clicked.connect(self.select_video)
        brow = QHBoxLayout()
        brow.addStretch(1)
        brow.addWidget(sel_btn)
        brow.addStretch(1)
        wl.addLayout(brow)

        wl.addStretch(2)
        self.stack.addWidget(welcome)

        # ---- Work page ----
        work = QWidget()
        wlayout = QVBoxLayout(work)

        top = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.clicked.connect(self.go_back)
        top.addWidget(back_btn)
        self.video_name_label = QLabel("No video selected")
        self.video_name_label.setWordWrap(True)
        top.addWidget(self.video_name_label, 1)
        wlayout.addLayout(top)

        self.info_label = QLabel("")
        wlayout.addWidget(self.info_label)

        tabs = QTabWidget()
        wlayout.addWidget(tabs, 1)

        # Embed tab
        embed_widget = QWidget()
        el = QVBoxLayout(embed_widget)

        srow = QHBoxLayout()
        self.sub_label = QLabel("No subtitle selected (optional)")
        sbtn = QPushButton("Select Subtitle…")
        sbtn.clicked.connect(self.select_subtitle)
        srow.addWidget(sbtn)
        srow.addWidget(self.sub_label, 1)
        el.addLayout(srow)

        orow = QHBoxLayout()
        orow.addWidget(QLabel("Output:"))
        self.embed_out = QLineEdit()
        orow.addWidget(self.embed_out, 1)
        obtn = QPushButton("Browse…")
        obtn.clicked.connect(self.browse_embed_out)
        orow.addWidget(obtn)
        el.addLayout(orow)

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
        el.addLayout(opts)

        self.embed_btn = QPushButton("Embed")
        self.embed_btn.clicked.connect(self.do_embed)
        el.addWidget(self.embed_btn)
        el.addStretch(1)

        tabs.addTab(embed_widget, "Embed")

        # Extract tab
        extract_widget = QWidget()
        xl = QVBoxLayout(extract_widget)

        self.sub_list = QListWidget()
        self.sub_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        xl.addWidget(QLabel("Embedded subtitle streams (select to extract):"))
        xl.addWidget(self.sub_list, 1)

        drow = QHBoxLayout()
        drow.addWidget(QLabel("Output dir:"))
        self.extract_dir = QLineEdit()
        drow.addWidget(self.extract_dir, 1)
        dbtn = QPushButton("Browse…")
        dbtn.clicked.connect(self.browse_extract_dir)
        drow.addWidget(dbtn)
        xl.addLayout(drow)

        frow = QHBoxLayout()
        frow.addWidget(QLabel("Output format:"))
        self.extract_format = QComboBox()
        self.extract_format.addItems(["Original", "srt", "ass", "vtt"])
        frow.addWidget(self.extract_format)
        frow.addStretch(1)
        xl.addLayout(frow)

        self.extract_btn = QPushButton("Extract Selected")
        self.extract_btn.clicked.connect(self.do_extract)
        xl.addWidget(self.extract_btn)

        tabs.addTab(extract_widget, "Extract")

        # Convert tab
        convert_widget = QWidget()
        cl = QVBoxLayout(convert_widget)

        crow = QHBoxLayout()
        self.conv_in_label = QLabel("No subtitle selected")
        cbtn = QPushButton("Select Subtitle…")
        cbtn.clicked.connect(self.select_conv_input)
        crow.addWidget(cbtn)
        crow.addWidget(self.conv_in_label, 1)
        cl.addLayout(crow)

        frow = QHBoxLayout()
        frow.addWidget(QLabel("Output format:"))
        self.conv_format = QComboBox()
        self.conv_format.addItems(["srt", "ass", "vtt"])
        self.conv_format.currentTextChanged.connect(self._update_conv_out)
        frow.addWidget(self.conv_format)
        frow.addStretch(1)
        cl.addLayout(frow)

        orow2 = QHBoxLayout()
        orow2.addWidget(QLabel("Output:"))
        self.conv_out = QLineEdit()
        orow2.addWidget(self.conv_out, 1)
        cobtn = QPushButton("Browse…")
        cobtn.clicked.connect(self.browse_conv_out)
        orow2.addWidget(cobtn)
        cl.addLayout(orow2)

        self.conv_btn = QPushButton("Convert")
        self.conv_btn.clicked.connect(self.do_convert)
        cl.addWidget(self.conv_btn)
        cl.addStretch(1)

        tabs.addTab(convert_widget, "Convert")

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        wlayout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(160)
        wlayout.addWidget(self.log)

        self.stack.addWidget(work)

        self._subtitle_path: str | None = None
        self._conv_input: str | None = None

    # ---- helpers ----

    def _icon_path(self) -> Path | None:
        # Try installed location first, then source tree.
        candidates = [
            Path.home() / ".local/share/icons/hicolor/256x256/apps/subkit.png",
            Path(__file__).resolve().parent.parent / "assets" / "icon.svg",
            Path(__file__).resolve().parent.parent / "assets" / "icons" / "256x256.png",
        ]
        for c in candidates:
            if c.exists():
                return c
        return None

    @property
    def subtitle_path(self) -> str | None:
        return self._subtitle_path

    # ---- actions ----

    def log_msg(self, msg: str):
        self.log.append(msg)

    def select_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select video", "", "Video files (*.mp4 *.mkv *.avi *.mov *.webm *.m4v *.ts);;All files (*)"
        )
        if not path:
            return
        self.video_path = path
        self.video_name_label.setText(Path(path).name)
        try:
            info = ft.video_info(path)
            self.info_label.setText(
                f"Format: {info['format']} | {info['width']}x{info['height']} | "
                f"codec: {info['video_codec']} | duration: {ft.format_duration(info['duration'])}"
            )
        except Exception as e:
            self.info_label.setText(f"Probe error: {e}")
        self.subs = ft.list_subtitles(path)
        self.sub_list.clear()
        for s in self.subs:
            label = f"#{s['index']}  {s['codec']}  lang={s['language'] or '?'}  title={s['title'] or '-'}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, s)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            self.sub_list.addItem(item)
        self.embed_btn.setEnabled(True)
        self.extract_btn.setEnabled(bool(self.subs))
        p = Path(path)
        self.embed_out.setText(str(p.parent / f"{p.stem}_embedded{p.suffix}"))
        self.extract_dir.setText(ft.default_extract_dir(path))
        self.log_msg(f"Selected video: {path} ({len(self.subs)} subtitle stream(s))")
        self.stack.setCurrentIndex(1)

    def select_subtitle(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select subtitle", "", "All files (*);;Subtitle files (*.srt *.ass *.ssa *.vtt *.sub *.idx *.sup *.txt)"
        )
        if path:
            self.sub_label.setText(path)
            self._subtitle_path = path

    def browse_embed_out(self):
        path, _ = QFileDialog.getSaveFileName(self, "Output video", self.embed_out.text(), "Video files (*.mkv *.mp4 *.mov *.webm);;All files (*)")
        if path:
            self.embed_out.setText(path)

    def browse_extract_dir(self):
        d = QFileDialog.getExistingDirectory(self, "Output directory", self.extract_dir.text())
        if d:
            self.extract_dir.setText(d)

    def select_conv_input(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select subtitle", "", "All files (*);;Subtitle files (*.srt *.ass *.ssa *.vtt *.sub)"
        )
        if not path:
            return
        self._conv_input = path
        self.conv_in_label.setText(Path(path).name)
        self._update_conv_out()

    def _update_conv_out(self):
        if not self._conv_input:
            return
        ext = self.conv_format.currentText().strip().lstrip(".")
        p = Path(self._conv_input)
        self.conv_out.setText(str(p.parent / f"{p.stem}.{ext}"))

    def browse_conv_out(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Output subtitle", self.conv_out.text(), "Subtitle files (*.srt *.ass *.vtt);;All files (*)"
        )
        if path:
            self.conv_out.setText(path)

    def do_convert(self):
        if not getattr(self, "_conv_input", None):
            QMessageBox.warning(self, "No input", "Please select a subtitle file first.")
            return
        out = self.conv_out.text().strip()
        if not out:
            QMessageBox.warning(self, "No output", "Please specify output path.")
            return
        self._run_task(ft.convert_subtitle, self._conv_input, out)

    def go_back(self):
        self.video_path = None
        self.subs = []
        self._subtitle_path = None
        self._conv_input = None
        self.conv_in_label.setText("No subtitle selected")
        self.conv_out.setText("")
        self.sub_list.clear()
        self.info_label.setText("")
        self.video_name_label.setText("No video selected")
        self.stack.setCurrentIndex(0)

    def do_embed(self):
        if not self.video_path:
            return
        sub = self.subtitle_path
        if not sub:
            QMessageBox.warning(self, "No subtitle", "Please select a subtitle file first.")
            return
        out = self.embed_out.text().strip()
        if not out:
            QMessageBox.warning(self, "No output", "Please specify output path.")
            return
        self._run_task(
            ft.embed,
            self.video_path,
            sub,
            out,
            burn=self.burn_check.isChecked(),
            language=self.lang_edit.text().strip() or None,
            title=self.title_edit.text().strip() or None,
        )

    def do_extract(self):
        if not self.video_path:
            return
        selected = []
        for i in range(self.sub_list.count()):
            item = self.sub_list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                selected.append(item.data(Qt.ItemDataRole.UserRole))
        if not selected:
            QMessageBox.warning(self, "None selected", "Select at least one subtitle stream.")
            return
        out_dir = self.extract_dir.text().strip()
        if not out_dir:
            out_dir = ft.default_extract_dir(self.video_path)
            self.extract_dir.setText(out_dir)
        fmt = self.extract_format.currentText().strip()
        target = None if fmt == "Original" else fmt
        self._run_task(ft.extract, self.video_path, selected, out_dir, target_format=target)

    def _run_task(self, fn, *args, **kwargs):
        if self.worker and self.worker.isRunning():
            QMessageBox.information(self, "Busy", "A task is already running.")
            return
        self.progress.setVisible(True)
        self.log_msg("Starting…")
        self.worker = Worker(fn, *args, **kwargs)
        self.worker.log.connect(self.log_msg)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def _on_finished(self, result):
        self.progress.setVisible(False)
        status, payload = result
        if status == "err":
            self.log_msg(f"ERROR: {payload}")
            QMessageBox.critical(self, "Error", payload)
            return
        self.log_msg("Done.")
        if isinstance(payload, list):
            for sub, path, code in payload:
                self.log_msg(f"  stream #{sub['index']} ({sub['codec']}) -> {path}  (exit {code})")
        else:
            self.log_msg(f"  output: {payload if not isinstance(payload, int) else ''}")
        QMessageBox.information(self, "Done", "Operation completed.")