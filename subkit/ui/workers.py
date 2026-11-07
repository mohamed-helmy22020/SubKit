"""Background worker for long-running ffmpeg tasks."""

from __future__ import annotations

from PyQt6.QtCore import QThread, pyqtSignal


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