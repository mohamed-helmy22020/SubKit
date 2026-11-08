"""Background worker for batch subtitle extraction."""

from __future__ import annotations

import threading

from PyQt6.QtCore import QThread, pyqtSignal

from .. import ffmpeg as ft


class BatchExtractWorker(QThread):
    log = pyqtSignal(str)
    overall = pyqtSignal(int, int)
    current = pyqtSignal(float, float)
    finished = pyqtSignal(object)

    def __init__(self, folder, target_format=None):
        super().__init__()
        self.folder = folder
        self.target_format = target_format
        self.pause_event = threading.Event()
        self.cancel_event = threading.Event()

    def run(self):
        try:
            result = ft.extract_folder(
                self.folder,
                on_log=self.log.emit,
                on_overall=self.overall.emit,
                on_current=self._on_current,
                pause_event=self.pause_event,
                cancel_event=self.cancel_event,
                target_format=self.target_format,
            )
            self.finished.emit(("ok", result))
        except Exception as exc:
            self.finished.emit(("err", str(exc)))

    def _on_current(self, current, total):
        self.current.emit(float(current or 0), float(total or 0))

    def pause(self):
        self.pause_event.set()

    def resume(self):
        self.pause_event.clear()

    def cancel(self):
        self.cancel_event.set()
        self.pause_event.clear()

    @property
    def paused(self):
        return self.pause_event.is_set()
