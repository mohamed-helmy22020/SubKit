"""List widget for embedded subtitle streams with drag-out support."""

from __future__ import annotations

from PyQt6.QtCore import QMimeData, Qt, QUrl
from PyQt6.QtGui import QDrag
from PyQt6.QtWidgets import QAbstractItemView, QListWidget


class SubtitleListWidget(QListWidget):
    """List of embedded subtitle streams.

    Dragging an item extracts it to a temporary file first, then hands the
    file URL to the platform drag-and-drop system so it can be copied to a
    file manager (Explorer, Nautilus, Dolphin, ...).
    """

    def __init__(self, extract_tab):
        super().__init__()
        self.extract_tab = extract_tab
        self.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.setDragEnabled(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.setDefaultDropAction(Qt.DropAction.CopyAction)

    def startDrag(self, supportedActions):
        items = self.selectedItems()
        if not items:
            return
        paths = self.extract_tab.extract_for_drag(items)
        if not paths:
            return
        mime = QMimeData()
        mime.setUrls([QUrl.fromLocalFile(path) for path in paths])
        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.exec(Qt.DropAction.CopyAction)
