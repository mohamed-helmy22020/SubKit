"""Batch extraction screen."""

from __future__ import annotations

import time
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .batch_worker import BatchExtractWorker


class BatchPage(QWidget):
    def __init__(self, main):
        super().__init__()
        self.main = main
        self.worker = None
        self._start_time = None
        self._total_videos = 0
        self._done_videos = 0

        layout = QVBoxLayout(self)

        self.title = QLabel("Batch Extract")
        self.title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(self.title)

        self.folder_label = QLabel("")
        self.folder_label.setWordWrap(True)
        self.folder_label.setStyleSheet("color: #94a3b8;")
        layout.addWidget(self.folder_label)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 1)

        progress_widget = QWidget()
        pl = QVBoxLayout(progress_widget)

        self.overall_label = QLabel("Videos: 0/0")
        pl.addWidget(self.overall_label)
        self.overall_bar = QProgressBar()
        self.overall_bar.setRange(0, 1)
        self.overall_bar.setValue(0)
        pl.addWidget(self.overall_bar)

        pl.addSpacing(12)
        self.current_label = QLabel("Current video: waiting…")
        pl.addWidget(self.current_label)
        self.current_bar = QProgressBar()
        self.current_bar.setRange(0, 100)
        self.current_bar.setValue(0)
        pl.addWidget(self.current_bar)

        self.eta_label = QLabel("")
        pl.addWidget(self.eta_label)

        row = QHBoxLayout()
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.clicked.connect(self.stop)
        row.addWidget(self.stop_btn)
        self.continue_btn = QPushButton("Continue")
        self.continue_btn.setEnabled(False)
        self.continue_btn.clicked.connect(self.continue_)
        row.addWidget(self.continue_btn)
        row.addStretch(1)
        self.back_btn = QPushButton("Back to Welcome")
        self.back_btn.clicked.connect(self.back)
        row.addWidget(self.back_btn)
        pl.addLayout(row)
        pl.addStretch(1)

        self.tabs.addTab(progress_widget, "Progress")

        logs_widget = QWidget()
        ll = QVBoxLayout(logs_widget)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        ll.addWidget(self.log, 1)
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.log.clear)
        ll.addWidget(clear_btn)
        self.tabs.addTab(logs_widget, "Logs")

    def start(self, folder: str):
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(5000)

        self.folder = folder
        self.folder_label.setText(f"Folder: {folder}")
        self.title.setText("Batch Extract")
        self.log.clear()
        self.overall_bar.setRange(0, 1)
        self.overall_bar.setValue(0)
        self.current_bar.setValue(0)
        self.current_label.setText("Current video: waiting…")
        self.overall_label.setText("Videos: 0/0")
        self.eta_label.setText("")
        self._start_time = time.time()
        self._total_videos = 0
        self._done_videos = 0
        self.stop_btn.setEnabled(True)
        self.continue_btn.setEnabled(False)
        self.back_btn.setEnabled(True)

        self.worker = BatchExtractWorker(folder)
        self.worker.log.connect(self._on_log)
        self.worker.overall.connect(self._on_overall)
        self.worker.current.connect(self._on_current)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def _on_log(self, msg: str):
        self.log.append(msg)

    def _on_overall(self, done: int, total: int):
        self._done_videos = done
        self._total_videos = total
        self.overall_bar.setRange(0, max(total, 1))
        self.overall_bar.setValue(done)
        self.overall_label.setText(f"Videos: {done}/{total}")
        if done > 0 and total > 0 and self._start_time is not None:
            elapsed = time.time() - self._start_time
            eta = elapsed / done * (total - done)
            self.eta_label.setText(f"ETA: {self._format_eta(eta)}")

    def _on_current(self, current: float, total: float):
        if total and total > 0:
            pct = min(100, int(current / total * 100))
            self.current_bar.setValue(pct)
            self.current_label.setText(f"Current video: {pct}%")
        else:
            self.current_bar.setValue(0)
            self.current_label.setText("Current video: processing…")

    def _on_finished(self, result):
        status, payload = result
        self.stop_btn.setEnabled(False)
        self.continue_btn.setEnabled(False)
        if status == "err":
            self._on_log(f"ERROR: {payload}")
            self.title.setText("Batch Extract — failed")
            return
        if payload.get("cancelled"):
            self.title.setText("Batch Extract — stopped")
        else:
            self.title.setText("Batch Extract — done")
            self.current_bar.setValue(100)
            self.current_label.setText("Current video: done")
        self.eta_label.setText("")

    def stop(self):
        if self.worker and self.worker.isRunning():
            self.worker.pause()
            self.stop_btn.setEnabled(False)
            self.continue_btn.setEnabled(True)
            self._on_log("Paused. Press Continue to resume.")

    def continue_(self):
        if self.worker and self.worker.isRunning():
            self.worker.resume()
            self.stop_btn.setEnabled(True)
            self.continue_btn.setEnabled(False)
            self._on_log("Resumed.")

    def cancel_and_wait(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(10000)

    def back(self):
        self.cancel_and_wait()
        self.main.stack.setCurrentWidget(self.main.welcome_page)

    @staticmethod
    def _format_eta(seconds: float) -> str:
        seconds = max(0, int(seconds))
        h, rem = divmod(seconds, 3600)
        m, s = divmod(rem, 60)
        if h:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"
