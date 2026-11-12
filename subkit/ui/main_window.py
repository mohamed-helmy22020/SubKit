"""Main window for SubKit."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from PyQt6.QtCore import QEvent, Qt, QTimer
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QStackedWidget,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .workers import Worker
from .welcome_page import WelcomePage
from .embed_tab import EmbedTab
from .extract_tab import ExtractTab
from .convert_tab import ConvertTab
from .convert_embedded_tab import ConvertEmbeddedTab
from .style_tab import StyleTab
from .batch_page import BatchPage
from .dnd import (
    paths_from_mime,
    has_supported,
    is_folder,
    is_video_file,
    is_subtitle_file,
)
from .. import ffmpeg as ft


from PyQt6.QtWidgets import QMainWindow as _QMainWindow


class _DropOverlay(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.main = parent
        self.setAcceptDrops(True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel("Drop video/subtitle files to add")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet(
            "color: #f1f5f9; font-size: 22px; font-weight: 700;"
            "background: transparent; border: none;"
        )
        layout.addWidget(self.label)
        self.hide()

    def set_hint(self, text: str):
        self.label.setText(text)

    def paintEvent(self, event):
        from PyQt6.QtGui import QPainter, QColor, QPen, QFont
        from PyQt6.QtCore import Qt as _Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect().adjusted(6, 6, -6, -6)
        # semi-transparent background
        p.fillRect(self.rect(), QColor(15, 23, 42, 158))
        # dashed border
        pen = QPen(QColor("#818cf8"))
        pen.setWidth(3)
        pen.setStyle(_Qt.PenStyle.DashLine)
        p.setPen(pen)
        p.drawRoundedRect(rect, 14, 14)
        p.end()

    def dragEnterEvent(self, event):
        if self.main.can_accept_paths(paths_from_mime(event.mimeData())):
            self.main.note_drag_position(self, event.position())
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if self.main.can_accept_paths(paths_from_mime(event.mimeData())):
            self.main.note_drag_position(self, event.position())
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.main._handle_drag_leave()
        event.accept()

    def leaveEvent(self, event):
        self.main._handle_drag_leave()
        super().leaveEvent(event)

    def dropEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        self.main.hide_drop_overlay()
        if not self.main.can_accept_paths(paths):
            event.ignore()
            return
        self.main.handle_dropped_paths(paths)
        event.acceptProposedAction()


class MainWindow(_QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SubKit - Subtitle Embed / Extract")
        self.resize(820, 640)

        self.video_path = None
        self.subs = []
        self.worker = None
        self._pending_subtitle = None
        self.setAcceptDrops(True)

        central = QWidget()
        self.setCentralWidget(central)
        central.setObjectName("central")
        central.setAcceptDrops(True)
        self._central = central
        root = QVBoxLayout(central)

        self.setStyleSheet(
            """
            QWidget#central { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #0f172a, stop:1 #1e1b4b); color: #f1f5f9; }
            QLabel { color: #f1f5f9; }
            QPushButton { background: #6366f1; color: #ffffff; border: none; border-radius: 10px; padding: 8px 18px; font-weight: 600; }
            QPushButton:hover { background: #818cf8; }
            QPushButton:pressed { background: #4f46e5; }
            QPushButton:disabled { background: #334155; color: #64748b; }
            QLineEdit, QTextEdit, QListWidget { background: #1e293b; color: #f1f5f9; border: 1px solid #334155; border-radius: 8px; padding: 6px; }
            QLineEdit:focus, QTextEdit:focus, QListWidget:focus { border: 1px solid #818cf8; }
            QTabWidget::pane { border: 1px solid #334155; border-radius: 8px; background: #1e293b; }
            QTabBar::tab { background: #334155; color: #cbd5e1; padding: 8px 16px; border-top-left-radius: 8px; border-top-right-radius: 8px; margin-right: 4px; }
            QTabBar::tab:selected { background: #6366f1; color: #ffffff; }
            QProgressBar { background: #1e293b; border: 1px solid #334155; border-radius: 6px; text-align: center; color: #f1f5f9; }
            QProgressBar::chunk { background: #6366f1; border-radius: 5px; }
            QCheckBox { color: #f1f5f9; }
            QComboBox { background: #1e293b; color: #f1f5f9; border: 1px solid #334155; border-radius: 8px; padding: 4px; }
            QWidget[dragHover="true"] { border: 2px dashed #818cf8; background: rgba(99,102,241,0.18); }
            """
        )

        self.stack = QStackedWidget()
        root.addWidget(self.stack, 1)

        self.welcome_page = WelcomePage(self)
        self.stack.addWidget(self.welcome_page)
        self._recent = self._load_recent()
        self.welcome_page.set_recent(self._recent)

        work = QWidget()
        wlayout = QVBoxLayout(work)

        top = QHBoxLayout()
        self.back_btn = QPushButton("← Back")
        self.back_btn.setEnabled(False)
        self.back_btn.clicked.connect(self.go_back)
        top.addWidget(self.back_btn)
        self.video_name_label = QLabel("No video selected")
        self.video_name_label.setWordWrap(True)
        top.addWidget(self.video_name_label, 1)
        wlayout.addLayout(top)

        self.info_label = QLabel("")
        wlayout.addWidget(self.info_label)

        self.tabs = QTabWidget()
        tabs = self.tabs
        wlayout.addWidget(tabs, 1)

        self.embed_tab = EmbedTab(self)
        self.extract_tab = ExtractTab(self)
        self.convert_tab = ConvertTab(self)
        self.style_tab = StyleTab(self)
        self.convert_embedded_tab = ConvertEmbeddedTab(self)
        tabs.addTab(self.embed_tab, "Embed")
        tabs.addTab(self.extract_tab, "Extract")
        tabs.addTab(self.convert_tab, "Convert")
        tabs.addTab(self.style_tab, "Style")
        tabs.addTab(self.convert_embedded_tab, "Convert Embedded")

        # Aliases for existing logic
        self.sub_label = self.embed_tab.sub_label
        self.embed_out = self.embed_tab.embed_out
        self.burn_check = self.embed_tab.burn_check
        self.lang_edit = self.embed_tab.lang_edit
        self.title_edit = self.embed_tab.title_edit
        self.embed_btn = self.embed_tab.embed_btn
        self.hw_accel = self.embed_tab.hw_accel
        self.crf_edit = self.embed_tab.crf_edit

        self.sub_list = self.extract_tab.sub_list
        self.extract_dir = self.extract_tab.extract_dir
        self.extract_format = self.extract_tab.extract_format
        self.extract_btn = self.extract_tab.extract_btn

        self.conv_in_label = self.convert_tab.conv_in_label
        self.conv_format = self.convert_tab.conv_format
        self.conv_out = self.convert_tab.conv_out
        self.conv_btn = self.convert_tab.conv_btn

        self.convert_embedded_format = self.convert_embedded_tab.conv_format
        self.convert_embedded_out = self.convert_embedded_tab.conv_out
        self.convert_embedded_btn = self.convert_embedded_tab.conv_btn

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setVisible(False)
        wlayout.addWidget(self.progress)

        erow = QHBoxLayout()
        self.eta_label = QLabel("")
        erow.addWidget(self.eta_label, 1)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self.cancel_task)
        erow.addWidget(self.cancel_btn)
        wlayout.addLayout(erow)

        # Logs tab
        logs_widget = QWidget()
        ll = QVBoxLayout(logs_widget)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        ll.addWidget(self.log, 1)
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.log.clear)
        ll.addWidget(clear_btn)

        tabs.addTab(logs_widget, "Logs")

        self.stack.addWidget(work)

        self.batch_page = BatchPage(self)
        self.stack.addWidget(self.batch_page)

        self._subtitle_path = None
        self._conv_input = None
        self._current_outputs = []
        self._cancelled = False

        self._drop_overlay = _DropOverlay(self)

        # While the overlay is visible we watch drag events application-wide.
        # Wayland (and some X11 setups) do not update QCursor during a drag,
        # and leaving through the title bar may not deliver drag-leave to the
        # widget under the pointer, so track the drag's own coordinates too.
        self._last_drag_global = None
        self._last_drag_ts = 0.0
        self._drag_filter_installed = False

        self._overlay_timer = QTimer(self)
        self._overlay_timer.setInterval(100)
        self._overlay_timer.timeout.connect(self._check_overlay_pointer)

    # ---- Drag and drop -------------------------------------------------
    def _set_drag_hover(self, on: bool):
        self.setProperty("dragHover", on)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def _on_welcome(self) -> bool:
        return (
            getattr(self, "stack", None) is not None
            and self.stack.currentWidget() is self.welcome_page
        )

    def can_accept_paths(self, paths) -> bool:
        """Return True if the current screen accepts these dropped paths."""
        paths = list(paths or [])
        if not has_supported(paths):
            return False
        # Folders start a batch run, which is only offered on the welcome screen.
        if any(is_folder(p) for p in paths) and not self._on_welcome():
            return False
        return True

    def show_drop_overlay(self):
        if getattr(self, "_drop_overlay", None) is not None:
            if self._on_welcome():
                self._drop_overlay.set_hint(
                    "Drop video/subtitle files, or a folder to batch extract"
                )
            else:
                self._drop_overlay.set_hint("Drop video/subtitle files to add")
            self._drop_overlay.setGeometry(self.rect())
            self._drop_overlay.raise_()
            self._drop_overlay.show()
            self._last_drag_global = None
            self._last_drag_ts = time.time()
            self._overlay_timer.start()
            if not self._drag_filter_installed:
                app = QApplication.instance()
                if app is not None:
                    app.installEventFilter(self)
                    self._drag_filter_installed = True

    def hide_drop_overlay(self):
        if getattr(self, "_drop_overlay", None) is not None:
            self._drop_overlay.hide()
        if getattr(self, "_overlay_timer", None) is not None:
            self._overlay_timer.stop()
        if getattr(self, "_drag_filter_installed", False):
            app = QApplication.instance()
            if app is not None:
                app.removeEventFilter(self)
            self._drag_filter_installed = False
        try:
            self.statusBar().clearMessage()
        except Exception:
            pass

    def _near_window_edge(self, pos) -> bool:
        margin = 40
        return (
            pos.y() <= margin
            or pos.x() <= margin
            or pos.x() >= self.width() - margin
            or pos.y() >= self.height() - margin
        )

    def _drag_point_is_outside(self, global_pos) -> bool:
        if global_pos is None:
            return False
        local = self.mapFromGlobal(global_pos)
        return not self.rect().contains(local)

    def note_drag_position(self, widget, pos):
        """Record the latest drag position from a widget-local event."""
        try:
            point = pos.toPoint() if hasattr(pos, "toPoint") else pos
            global_pos = widget.mapToGlobal(point)
        except Exception:
            return
        self._last_drag_global = global_pos
        self._last_drag_ts = time.time()
        if self._drag_point_is_outside(global_pos):
            QTimer.singleShot(0, self.hide_drop_overlay)

    def eventFilter(self, obj, event):
        if getattr(self, "_drop_overlay", None) is None or not self._drop_overlay.isVisible():
            return super().eventFilter(obj, event)

        etype = event.type()
        if etype in (QEvent.Type.DragEnter, QEvent.Type.DragMove) and isinstance(obj, QWidget):
            try:
                global_pos = obj.mapToGlobal(event.position().toPoint())
            except Exception:
                global_pos = None
            if global_pos is not None:
                self._last_drag_global = global_pos
                self._last_drag_ts = time.time()
                if self._drag_point_is_outside(global_pos):
                    QTimer.singleShot(0, self.hide_drop_overlay)
        elif etype in (QEvent.Type.DragLeave, QEvent.Type.Leave):
            self._handle_drag_leave()
        elif etype == QEvent.Type.Drop:
            QTimer.singleShot(0, self.hide_drop_overlay)
        return super().eventFilter(obj, event)

    def _handle_drag_leave(self):
        # A drag-leave can mean either "moved to another widget inside the
        # window" or "left the window". If another drag event arrives quickly
        # we keep the overlay; otherwise the drag really left, so hide it.
        if self._last_drag_global is not None:
            local = self.mapFromGlobal(self._last_drag_global)
            if not self.rect().contains(local) or self._near_window_edge(local):
                QTimer.singleShot(0, self.hide_drop_overlay)
                return
        QTimer.singleShot(120, self._hide_if_drag_stale)

    def _hide_if_drag_stale(self):
        if getattr(self, "_drop_overlay", None) is None or not self._drop_overlay.isVisible():
            return
        if time.time() - self._last_drag_ts >= 0.12:
            self.hide_drop_overlay()

    def _check_overlay_pointer(self):
        if getattr(self, "_drop_overlay", None) is None or not self._drop_overlay.isVisible():
            self._overlay_timer.stop()
            return

        # Prefer the position reported by the drag events; fall back to the
        # cursor when no drag event has been seen yet.
        global_pos = self._last_drag_global
        if global_pos is None:
            from PyQt6.QtGui import QCursor

            global_pos = QCursor.pos()
        local = self.mapFromGlobal(global_pos)
        if not self.rect().contains(local):
            self.hide_drop_overlay()
            return
        stale = time.time() - self._last_drag_ts
        # If the drag stalls at the window edge, it likely moved onto the
        # title bar / non-client area where Qt stops sending drag events.
        if self._last_drag_global is not None and stale > 0.35 and self._near_window_edge(local):
            self.hide_drop_overlay()
            return
        # Last-resort: no drag events at all for a while means the drag left
        # the application (or is paused); hide and let the next move re-show.
        if stale > 1.0:
            self.hide_drop_overlay()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if getattr(self, "_drop_overlay", None) is not None and self._drop_overlay.isVisible():
            self._drop_overlay.setGeometry(self.rect())

    def moveEvent(self, event):
        super().moveEvent(event)
        if getattr(self, "_drop_overlay", None) is not None and self._drop_overlay.isVisible():
            self._drop_overlay.setGeometry(self.rect())

    def dragEnterEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        if self.can_accept_paths(paths):
            self.show_drop_overlay()
            self.note_drag_position(self, event.position())
            try:
                self.statusBar().showMessage(
                    "Drop video/subtitle files, or a folder to batch extract…"
                    if self._on_welcome()
                    else "Drop video/subtitle files…"
                )
            except Exception:
                pass
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        if self.can_accept_paths(paths):
            if not self._drop_overlay.isVisible():
                self.show_drop_overlay()
            self.note_drag_position(self, event.position())
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self._handle_drag_leave()
        event.accept()

    def leaveEvent(self, event):
        if getattr(self, "_drop_overlay", None) is not None and self._drop_overlay.isVisible():
            self._handle_drag_leave()
        super().leaveEvent(event)

    def dropEvent(self, event):
        paths = paths_from_mime(event.mimeData())
        self.hide_drop_overlay()
        if not self.can_accept_paths(paths):
            event.ignore()
            return
        self.handle_dropped_paths(paths)
        if paths:
            self.log_msg("Dropped: " + ", ".join(paths))
        event.acceptProposedAction()

    def handle_dropped_paths(self, paths, target=None):
        if isinstance(paths, str):
            paths = [paths]
        paths = list(paths or [])
        folders = [p for p in paths if is_folder(p)]
        if folders and not self._on_welcome():
            try:
                self.statusBar().showMessage(
                    "Folders are only supported on the welcome screen", 3000
                )
            except Exception:
                pass
            return paths
        if folders:
            folder = folders[0]
            try:
                self.statusBar().showMessage(f"Batch folder: {folder}", 4000)
            except Exception:
                pass
            self.start_batch_extract(folder)
            return paths
        supported = [p for p in paths if is_video_file(p) or is_subtitle_file(p)]
        if supported:
            try:
                self.statusBar().showMessage("Dropped: " + ", ".join(supported), 4000)
            except Exception:
                pass
        elif paths:
            try:
                self.statusBar().showMessage("No supported video/subtitle files", 3000)
            except Exception:
                pass
        videos = [p for p in paths if is_video_file(p)]
        subs = [p for p in paths if is_subtitle_file(p)]
        # Default target inferred from the active screen / tab.
        if target is None:
            if self._on_welcome():
                target = "embed"
            else:
                aw = self.tabs.currentWidget() if hasattr(self, "tabs") else None
                if aw is self.convert_tab:
                    target = "convert"
                elif aw is self.embed_tab:
                    target = "embed"
                else:
                    target = "auto"
        for v in videos:
            self.select_video_path(v)
        # subtitle handling
        if target in ("convert",):
            for s in subs:
                self.select_conv_input_path(s)
        else:
            for s in subs:
                self.select_subtitle_path(s)
        return paths

    # aliases for compatibility
    def handle_drop(self, paths, target=None):
        return self.handle_dropped_paths(paths, target=target)

    def handle_dropped_files(self, paths, target=None):
        return self.handle_dropped_paths(paths, target=target)

    def on_drop(self, paths, target=None):
        return self.handle_dropped_paths(paths, target=target)

    def drop_paths(self, paths, target=None):
        return self.handle_dropped_paths(paths, target=target)

    def process_dropped_files(self, paths, target=None):
        return self.handle_dropped_paths(paths, target=target)

    def closeEvent(self, event):
        batch_running = (
            getattr(self, "batch_page", None) is not None
            and self.batch_page.worker is not None
            and self.batch_page.worker.isRunning()
        )
        if (self.worker and self.worker.isRunning()) or batch_running:
            from PyQt6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self, "Task running",
                "A task is running. Cancel it and exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
            if self.worker and self.worker.isRunning():
                self._cancelled = True
                self.worker.cancel()
                self.worker.wait(10000)
            if batch_running:
                self.batch_page.cancel_and_wait()
        event.accept()

    def _icon_path(self):
        candidates = [
            Path.home() / ".local/share/icons/hicolor/256x256/apps/subkit.png",
            Path(__file__).resolve().parent.parent.parent / "assets" / "icon.svg",
            Path(__file__).resolve().parent.parent.parent / "assets" / "icons" / "256x256.png",
        ]
        for c in candidates:
            if c.exists():
                return c
        return None

    @property
    def subtitle_path(self):
        return self._subtitle_path

    def log_msg(self, msg):
        self.log.append(msg)

    def go_to_work(self):
        if self.video_path:
            self.back_btn.setEnabled(True)
            self.stack.setCurrentIndex(1)

    def _recent_path(self):
        d = Path.home() / ".config" / "subkit"
        d.mkdir(parents=True, exist_ok=True)
        return d / "recent.json"

    def _load_recent(self):
        try:
            data = json.loads(self._recent_path().read_text())
            if isinstance(data, list):
                return [
                    p for p in data if isinstance(p, str) and Path(p).is_file()
                ][:3]
        except Exception:
            pass
        return []

    def _save_recent(self):
        try:
            self._recent_path().write_text(json.dumps(self._recent))
        except Exception:
            pass

    def _add_recent(self, path):
        if not Path(path).is_file():
            return
        if path in self._recent:
            self._recent.remove(path)
        self._recent.insert(0, path)
        self._recent = self._recent[:3]
        self._save_recent()

    def select_video(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Select video", "", "Video files (*.mp4 *.mkv *.avi *.mov *.webm *.m4v *.ts);;All files (*)"
        )
        if not path:
            return
        self.select_video_path(path)

    def select_batch_folder(self):
        from PyQt6.QtWidgets import QFileDialog
        folder = QFileDialog.getExistingDirectory(self, "Select folder with videos")
        if folder:
            self.start_batch_extract(folder)

    def start_batch_extract(self, folder: str):
        self.batch_page.prepare(folder)
        self.stack.setCurrentWidget(self.batch_page)

    def select_video_path(self, path: str):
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
        try:
            self.subs = ft.list_subtitles(path)
        except Exception as e:
            self.subs = []
            self.info_label.setText(f"Probe error: {e}")
            self.log_msg(f"Could not read subtitle streams from {path}: {e}")
        self.sub_list.clear()
        for s in self.subs:
            label = f"#{s['index']}  {s['codec']}  lang={s['language'] or '?'}  title={s['title'] or '-'}"
            from PyQt6.QtWidgets import QListWidgetItem
            from PyQt6.QtCore import Qt
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, s)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsDragEnabled)
            item.setCheckState(Qt.CheckState.Checked)
            self.sub_list.addItem(item)
        self.embed_btn.setEnabled(True)
        self.extract_btn.setEnabled(bool(self.subs))
        p = Path(path)
        self.embed_out.setText(str(p.parent / f"{p.stem}_embedded{p.suffix}"))
        self.extract_dir.setText(ft.default_extract_dir(path))
        self.convert_embedded_out.setText(str(p.parent / f"{p.stem}_converted.mkv"))
        self.log_msg(f"Selected video: {path} ({len(self.subs)} subtitle stream(s))")
        self.back_btn.setEnabled(True)
        self._add_recent(path)
        if self._pending_subtitle:
            self.select_subtitle_path(self._pending_subtitle)
            self._pending_subtitle = None
        self.stack.setCurrentIndex(1)

    def select_subtitle(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Select subtitle", "", "Subtitle files (*.srt *.ass *.ssa *.vtt *.sub *.idx *.sup *.txt);;All files (*)"
        )
        if path:
            self.select_subtitle_path(path)

    def select_subtitle_path(self, path: str):
        self.sub_label.setText(path)
        self._subtitle_path = path
        try:
            self.embed_tab.set_subtitle(path)
        except Exception:
            pass
        self.log_msg(f"Selected subtitle: {path}")

    def select_conv_input_path(self, path: str):
        self._conv_input = path
        self.conv_in_label.setText(Path(path).name)
        self._update_conv_out()
        try:
            self.convert_tab.set_input(path)
        except Exception:
            pass
        self.log_msg(f"Selected subtitle: {path}")

    def browse_embed_out(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(self, "Output video", self.embed_out.text(), "Video files (*.mkv *.mp4 *.mov *.webm);;All files (*)")
        if path:
            self.embed_out.setText(path)

    def browse_extract_dir(self):
        from PyQt6.QtWidgets import QFileDialog
        d = QFileDialog.getExistingDirectory(self, "Output directory", self.extract_dir.text())
        if d:
            self.extract_dir.setText(d)

    def select_conv_input(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Select subtitle", "", "Subtitle files (*.srt *.ass *.ssa *.vtt *.sub);;All files (*)"
        )
        if not path:
            return
        self.select_conv_input_path(path)

    def _update_conv_out(self):
        if not self._conv_input:
            return
        ext = self.conv_format.currentText().strip().lstrip(".")
        p = Path(self._conv_input)
        self.conv_out.setText(str(p.parent / f"{p.stem}.{ext}"))

    def browse_conv_out(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self, "Output subtitle", self.conv_out.text(), "Subtitle files (*.srt *.ass *.vtt);;All files (*)"
        )
        if path:
            self.conv_out.setText(path)

    def browse_convert_embedded_out(self):
        from PyQt6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self, "Output video", self.convert_embedded_out.text(), "Video files (*.mkv *.mp4 *.mov *.webm);;All files (*)"
        )
        if path:
            self.convert_embedded_out.setText(path)

    def do_convert_embedded(self):
        if not self.video_path:
            return
        out = self.convert_embedded_out.text().strip()
        if not out:
            QMessageBox.warning(self, "No output", "Please specify output path.")
            return
        tf = self.convert_embedded_format.currentText().strip()
        self.log_msg(f"Output: {out}")
        self._current_outputs = [out]
        self._run_task(ft.convert_embedded, self.video_path, out, target_format=tf)

    def go_back(self):
        if self.worker and self.worker.isRunning():
            from PyQt6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self, "Task running",
                "A task is running. Cancel it and go back?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
            self._cancelled = True
            self.worker.cancel()
            self.worker.wait(10000)
        self.back_btn.setEnabled(False)
        # keep the selected video so the user can return to the tabs screen
        self.stack.setCurrentIndex(0)
        self.welcome_page.set_recent(self._recent)
        if self.video_path:
            self.welcome_page.continue_btn.setVisible(True)
            self.welcome_page.continue_btn.setText(f"Continue with {Path(self.video_path).name}")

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
        self.log_msg(f"Output: {out}")
        self._current_outputs = [out]
        self._run_task(
            ft.embed,
            self.video_path,
            sub,
            out,
            burn=self.burn_check.isChecked(),
            language=self.lang_edit.text().strip() or None,
            title=self.title_edit.text().strip() or None,
            hw_accel=self._hw_accel_key(),
            crf=self._crf_value(),
            style=self.style_tab.get_style(),
            respect_ass=self.style_tab.respect_ass(),
        )

    def _hw_accel_key(self):
        text = self.hw_accel.currentText()
        if text.startswith("NVIDIA"):
            return "nvenc"
        if text.startswith("Apple"):
            return "videotoolbox"
        if text.startswith("Intel"):
            return "vaapi"
        return "cpu"

    def _crf_value(self):
        try:
            return int(self.crf_edit.text().strip())
        except (ValueError, AttributeError):
            return 23

    def do_extract(self):
        if not self.video_path:
            return
        selected = []
        for i in range(self.sub_list.count()):
            from PyQt6.QtWidgets import QListWidgetItem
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
        self.log_msg(f"Output dir: {out_dir}")
        self._current_outputs = ft.planned_extract_paths(self.video_path, selected, out_dir, target_format=target)
        self._run_task(ft.extract, self.video_path, selected, out_dir, target_format=target)

    def do_convert(self):
        if not getattr(self, "_conv_input", None):
            QMessageBox.warning(self, "No input", "Please select a subtitle file first.")
            return
        out = self.conv_out.text().strip()
        if not out:
            QMessageBox.warning(self, "No output", "Please specify output path.")
            return
        self.log_msg(f"Output: {out}")
        self._current_outputs = [out]
        self._run_task(ft.convert_subtitle, self._conv_input, out)

    def _run_task(self, fn, *args, **kwargs):
        if self.worker and self.worker.isRunning():
            QMessageBox.information(self, "Busy", "A task is already running.")
            return
        import threading
        self._cancel_event = threading.Event()
        self._op_start = time.time()
        self._cancelled = False
        self.progress.setVisible(True)
        self.progress.setValue(0)
        self.eta_label.setText("")
        self.cancel_btn.setEnabled(True)
        self.log_msg("Starting…")
        self.worker = Worker(fn, *args, cancel_event=self._cancel_event, **kwargs)
        self.worker.log.connect(self.log_msg)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def cancel_task(self):
        if self.worker and self.worker.isRunning():
            self._cancelled = True
            self.worker.cancel()
            self.cancel_btn.setText("Cancelling…")
            self.cancel_btn.setEnabled(False)
            self.log_msg("Cancelling…")

    def _on_progress(self, current, total):
        if total and total > 0:
            pct = min(100, int(current / total * 100))
            self.progress.setValue(pct)
            if current > 0:
                elapsed = time.time() - self._op_start
                eta = (total - current) * (elapsed / current)
                mins, secs = divmod(int(eta), 60)
                hrs, mins = divmod(mins, 60)
                if hrs:
                    self.eta_label.setText(f"ETA: {hrs}:{mins:02d}:{secs:02d}")
                else:
                    self.eta_label.setText(f"ETA: {mins}:{secs:02d}")

    def _on_finished(self, result):
        self.progress.setVisible(False)
        self.eta_label.setText("")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.setText("Cancel")
        if self._cancelled:
            for p in self._current_outputs:
                try:
                    if os.path.exists(p):
                        os.remove(p)
                except OSError:
                    pass
            self._current_outputs = []
            self.log_msg("Cancelled.")
            QMessageBox.information(self, "Cancelled", "Operation cancelled.")
            return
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