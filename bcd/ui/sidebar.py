from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)


class Sidebar(QFrame):
    new_chat_clicked = pyqtSignal()
    session_selected = pyqtSignal(str)

    def __init__(self) -> None:
        super().__init__(objectName="Sidebar")
        self.setFixedWidth(300)

        self._title = QLabel("Byo Chat Dev")
        self._subtitle = QLabel("BCD")
        self._subtitle.setStyleSheet("color: #94a3b8;")

        self._new_chat = QPushButton("New chat")
        self._new_chat.clicked.connect(self.new_chat_clicked.emit)
        self._new_chat.setStyleSheet(
            "QPushButton { background: transparent; border: none; border-radius: 12px; "
            "padding: 10px 10px; text-align: left; color: #e5e7eb; }"
            "QPushButton:hover { background: #202020; }"
        )

        self._list = QListWidget()
        self._list.itemSelectionChanged.connect(self._on_select)
        self._list.setStyleSheet(
            "QListWidget { background: transparent; border: none; }"
            "QListWidget::item { padding: 10px; border-radius: 12px; }"
            "QListWidget::item:hover { background: #202020; }"
            "QListWidget::item:selected { background: #2a2a2a; }"
        )

        header = QVBoxLayout()
        header.setSpacing(2)
        header.addWidget(self._title)
        header.addWidget(self._subtitle)

        header_row = QHBoxLayout()
        header_row.addLayout(header, 1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        layout.addLayout(header_row)
        layout.addWidget(self._new_chat)
        layout.addWidget(QLabel("Chats"))
        layout.addWidget(self._list, 1)

        self._title.setStyleSheet("font-weight: 700; font-size: 14px;")
        self._subtitle.setStyleSheet("color: #a3a3a3;")

    def add_or_update_session(self, session_id: str, title: str) -> None:
        for i in range(self._list.count()):
            item = self._list.item(i)
            if item.data(256) == session_id:
                item.setText(title)
                return

        item = QListWidgetItem(title)
        item.setData(256, session_id)
        self._list.insertItem(0, item)

    def select_session(self, session_id: str) -> None:
        for i in range(self._list.count()):
            item = self._list.item(i)
            if item.data(256) == session_id:
                self._list.setCurrentItem(item)
                return

    def _on_select(self) -> None:
        item = self._list.currentItem()
        if item is None:
            return
        self.session_selected.emit(item.data(256))
