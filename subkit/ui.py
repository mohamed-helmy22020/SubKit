"""PyQt6 GUI for SubKit."""

from __future__ import annotations

import os
from pathlib import Path

from PyQt6.QtCore import Qt, QThread, pyqtSignal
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
    QSplitter,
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
        self.resize(900, 700)

        self.video_path: str | None = None
        self.subs: list[dict] = []
        self.worker: Worker | None = None

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # --- Video selection ---
        vrow = QHBoxLayout()
        self.video_label = QLabel("No video selected")
        self.video_label.setWordWrap(True)
        vbtn = QPushButton("Select Video…")
        vbtn.clicked.connect(self.select_video)
        vrow.addWidget(vbtn)
        vrow.addWidget(self.video_label, 1)
        layout.addLayout(vrow)

        self.info_label = QLabel("")
        layout.addWidget(self.info_label)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setVisible(False)
        self._splitter = splitter

        # --- Embed section ---
        embed_box = QGroupBox("1. Embed subtitles into video")
        el = QVBoxLayout(embed_box)

        srow = QHBoxLayout()
        self.sub_label = QLabel("No subtitle selected (optional)")
        srow.addWidget(QPushButton("Select Subtitle…", clicked=self.select_subtitle))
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
        self.embed_btn.setEnabled(False)
        el.addWidget(self.embed_btn)

        splitter.addWidget(embed_box)

        # --- Extract section ---
        extract_box = QGroupBox("2. Extract embedded subtitles")
        xl = QVBoxLayout(extract_box)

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

        self.extract_btn = QPushButton("Extract Selected")
        self.extract_btn.clicked.connect(self.do_extract)
        self.extract_btn.setEnabled(False)
        xl.addWidget(self.extract_btn)

        splitter.addWidget(extract_box)

        layout.addWidget(splitter, 1)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(180)
        layout.addWidget(self.log)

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
        self.video_label.setText(path)
        try:
            info = ft.video_info(path)
            self.info_label.setText(
                f"Format: {info['format']} | {info['width']}x{info['height']} | "
                f"codec: {info['video_codec']} | duration: {info['duration']:.1f}s"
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
        self._splitter.setVisible(True)
        # default output paths
        p = Path(path)
        self.embed_out.setText(str(p.parent / f"{p.stem}_embedded{p.suffix}"))
        self.extract_dir.setText(ft.default_extract_dir(path))
        self.log_msg(f"Selected video: {path} ({len(self.subs)} subtitle stream(s))")

    def select_subtitle(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select subtitle", "", "Subtitle files (*.srt *.ass *.ssa *.vtt *.sub);;All files (*)"
        )
        if path:
            self.sub_label.setText(path)
            self._subtitle_path = path

    @property
    def subtitle_path(self) -> str | None:
        return getattr(self, "_subtitle_path", None)

    def browse_embed_out(self):
        path, _ = QFileDialog.getSaveFileName(self, "Output video", self.embed_out.text(), "Video files (*.mkv *.mp4 *.mov *.webm);;All files (*)")
        if path:
            self.embed_out.setText(path)

    def browse_extract_dir(self):
        d = QFileDialog.getExistingDirectory(self, "Output directory", self.extract_dir.text())
        if d:
            self.extract_dir.setText(d)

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
        self._run_task(ft.extract, self.video_path, selected, out_dir)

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