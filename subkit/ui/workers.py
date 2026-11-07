"""Background worker for long-running ffmpeg tasks."""

from __future__ import annotations

import threading

from PyQt6.QtCore import QThread, pyqtSignal


class Worker(QThread):
    log = pyqtSignal(str)
    progress = pyqtSignal(float, float)
    finished = pyqtSignal(object)

    def __init__(self, fn, *args, cancel_event=None, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.cancel_event = cancel_event or threading.Event()

    def run(self):
        try:
            kwargs = dict(self.kwargs)
            kwargs["on_progress"] = self._on_progress
            kwargs["cancel_event"] = self.cancel_event
            res = self.fn(*self.args, **kwargs)
            self.finished.emit(("ok", res))
        except Exception as e:
            self.finished.emit(("err", str(e)))

    def _on_progress(self, current, total):
        self.progress.emit(float(current or 0), float(total or 0))

    def cancel(self):
        self.cancel_event.set()