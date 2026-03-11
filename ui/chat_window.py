from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from bcd.core.ai_engine import AiEngine
from bcd.core.conversation_memory import ConversationMemory
from bcd.ui.message_widget import MessageWidget
from bcd.ui.sidebar import Sidebar
from bcd.utils.grammar_helper import normalize_user_text


DARK_QSS = """
QMainWindow { background: #0f172a; }
QWidget { color: #e5e7eb; font-family: 'Segoe UI'; }
QFrame#Sidebar { background: #0b1220; border-right: 1px solid #1f2937; }
QFrame#ChatArea { background: #0f172a; }
QScrollArea { border: none; }
QTextEdit { background: #0b1220; border: 1px solid #1f2937; border-radius: 10px; padding: 10px; }
QPushButton { background: #2563eb; border: none; padding: 10px 14px; border-radius: 10px; font-weight: 600; }
QPushButton:hover { background: #1d4ed8; }
QPushButton:disabled { background: #334155; }
QLabel#Thinking { color: #94a3b8; }
"""


@dataclass
class ChatSession:
    session_id: str
    title: str


class _Worker(QThread):
    done = pyqtSignal(str)

    def __init__(self, engine: AiEngine, memory: ConversationMemory, user_text: str) -> None:
        super().__init__()
        self._engine = engine
        self._memory = memory
        self._user_text = user_text

    def run(self) -> None:
        reply = self._engine.generate_reply(self._user_text, self._memory)
        self.done.emit(reply)


class ChatWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Byo Chat Dev (BCD)")
        self.setMinimumSize(1100, 720)

        self._engine = AiEngine()
        self._conversations = ConversationMemory()

        self._sidebar = Sidebar()
        self._sidebar.new_chat_clicked.connect(self._on_new_chat)
        self._sidebar.session_selected.connect(self._on_session_selected)

        self._chat_root = QFrame(objectName="ChatArea")
        self._chat_layout = QVBoxLayout(self._chat_root)
        self._chat_layout.setContentsMargins(16, 16, 16, 16)
        self._chat_layout.setSpacing(10)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._messages_container = QWidget()
        self._messages_layout = QVBoxLayout(self._messages_container)
        self._messages_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._messages_layout.setSpacing(12)
        self._scroll.setWidget(self._messages_container)

        self._thinking = QLabel("", objectName="Thinking")
        self._thinking.setVisible(False)

        self._composer = QTextEdit()
        self._composer.setPlaceholderText("Message BCD...")
        self._composer.setFixedHeight(90)
        self._composer.setAcceptRichText(False)
        self._composer.setFont(QFont("Segoe UI", 10))

        self._send_btn = QPushButton("Send")
        self._send_btn.clicked.connect(self._on_send)

        composer_row = QHBoxLayout()
        composer_row.setSpacing(10)
        composer_row.addWidget(self._composer, 1)
        composer_row.addWidget(self._send_btn, 0)

        self._chat_layout.addWidget(self._scroll, 1)
        self._chat_layout.addWidget(self._thinking, 0)
        self._chat_layout.addLayout(composer_row, 0)

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self._sidebar, 0)
        layout.addWidget(self._chat_root, 1)
        self.setCentralWidget(root)

        self.setStyleSheet(DARK_QSS)

        self._on_new_chat()

    def _scroll_to_bottom(self) -> None:
        bar = self._scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _add_message(self, role: str, text: str) -> None:
        is_user = role == "user"
        msg = MessageWidget(text=text, is_user=is_user)
        msg.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        self._messages_layout.addWidget(msg)
        self._scroll_to_bottom()

    def _clear_messages_ui(self) -> None:
        while self._messages_layout.count():
            item = self._messages_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _on_new_chat(self) -> None:
        session_id = self._conversations.create_new_session()
        self._sidebar.add_or_update_session(session_id, "New chat")
        self._sidebar.select_session(session_id)
        self._load_session(session_id)

    def _on_session_selected(self, session_id: str) -> None:
        self._load_session(session_id)

    def _load_session(self, session_id: str) -> None:
        self._conversations.set_active_session(session_id)
        self._clear_messages_ui()

        for msg in self._conversations.get_active_messages():
            self._add_message(msg["role"], msg["content"])

        if not self._conversations.get_active_messages():
            intro = (
                "Hi, I’m BCD — your AI developer assistant.\n\n"
                "Try:\n"
                "- /help\n"
                "- Ask about Python, React, Next.js, APIs, Git, debugging\n"
            )
            self._add_message("assistant", intro)
            self._conversations.add_assistant(intro)

    def _handle_command(self, normalized: str) -> bool:
        if normalized.strip().lower() == "/clear":
            self._conversations.clear_active()
            self._clear_messages_ui()
            self._thinking.setVisible(False)
            self._load_session(self._conversations.active_session_id)
            return True

        if normalized.strip().lower() == "/help":
            help_text = (
                "BCD can help with:\n"
                "- Python, JavaScript, TypeScript\n"
                "- React, React Native, Next.js\n"
                "- HTML/CSS/Tailwind\n"
                "- Firebase, APIs\n"
                "- Git workflows\n"
                "- Debugging and explaining code\n\n"
                "Commands:\n"
                "- /clear: clear current chat\n"
                "- /help: show this message\n"
            )
            self._add_message("assistant", help_text)
            self._conversations.add_assistant(help_text)
            return True

        return False

    def _on_send(self) -> None:
        raw = self._composer.toPlainText().strip()
        if not raw:
            return

        self._composer.clear()
        normalized = normalize_user_text(raw)

        if self._handle_command(normalized):
            return

        self._send_btn.setDisabled(True)
        self._thinking.setText("BCD is thinking...")
        self._thinking.setVisible(True)

        self._add_message("user", raw)
        self._conversations.add_user(normalized)

        if self._conversations.active_session_title == "New chat":
            self._conversations.set_active_title_from_first_user()
            self._sidebar.add_or_update_session(
                self._conversations.active_session_id,
                self._conversations.active_session_title,
            )

        self._worker = _Worker(self._engine, self._conversations, normalized)
        self._worker.done.connect(self._on_reply)
        self._worker.finished.connect(lambda: self._send_btn.setDisabled(False))
        self._worker.start()

    def _on_reply(self, reply: str) -> None:
        self._thinking.setVisible(False)
        self._add_message("assistant", reply)
        self._conversations.add_assistant(reply)
