from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtCore import Qt, QThread, QTimer, pyqtSignal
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
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from bcd.core.ai_engine import AiEngine
from bcd.core.conversation_memory import ConversationMemory
from bcd.ui.message_widget import MessageWidget
from bcd.ui.sidebar import Sidebar
from bcd.utils.grammar_helper import normalize_user_text


DARK_QSS = """
QMainWindow { background: #212121; }
QWidget { color: #e5e7eb; font-family: 'Segoe UI'; font-size: 13px; }

QFrame#Sidebar { background: #171717; border-right: 1px solid #262626; }
QFrame#ChatArea { background: #212121; }
QScrollArea { border: none; background: transparent; }
QScrollArea > QWidget { background: transparent; }
QScrollArea > QWidget > QWidget { background: transparent; }
QWidget#ScrollViewport { background: #212121; }
QWidget#MessagesContainer { background: transparent; }

QFrame#ComposerPill { background: #2a2a2a; border: 1px solid #3a3a3a; border-radius: 24px; }
QTextEdit#Composer { background: transparent; border: none; padding: 10px 6px; }
QToolButton#IconBtn {
  background: transparent; border: none; padding: 8px; border-radius: 18px;
}
QToolButton#IconBtn:hover { background: #333333; }

QLabel#Thinking { color: #a3a3a3; }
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
        try:
            reply = self._engine.generate_reply(self._user_text, self._memory)
        except Exception as e:
            reply = f"BCD error: {e}"
        self.done.emit(reply)


class ComposerTextEdit(QTextEdit):
    sendRequested = pyqtSignal()

    def keyPressEvent(self, e) -> None:  # type: ignore[override]
        if e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if e.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                super().keyPressEvent(e)
                return
            self.sendRequested.emit()
            return
        super().keyPressEvent(e)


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
        self._scroll.setStyleSheet("QScrollArea { background: transparent; }")
        self._scroll.viewport().setObjectName("ScrollViewport")

        self._messages_container = QWidget()
        self._messages_container.setObjectName("MessagesContainer")
        self._messages_layout = QVBoxLayout(self._messages_container)
        self._messages_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._messages_layout.setSpacing(16)

        # Full-width chat area. Keep comfortable side padding like ChatGPT.
        self._messages_layout.setContentsMargins(28, 18, 28, 18)
        self._scroll.setWidget(self._messages_container)

        self._thinking = QLabel("", objectName="Thinking")
        self._thinking.setVisible(False)
        self._thinking_base = "BCD is thinking"
        self._thinking_dots = 0
        self._thinking_timer = QTimer(self)
        self._thinking_timer.setInterval(350)
        self._thinking_timer.timeout.connect(self._tick_thinking)

        self._composer_pill = QFrame(objectName="ComposerPill")
        pill_layout = QHBoxLayout(self._composer_pill)
        pill_layout.setContentsMargins(14, 6, 14, 6)
        pill_layout.setSpacing(10)

        self._plus_btn = QToolButton(objectName="IconBtn")
        self._plus_btn.setText("+")
        self._plus_btn.setFixedSize(36, 36)

        self._composer = ComposerTextEdit(objectName="Composer")
        self._composer.setPlaceholderText("Ask anything")
        self._composer.setFixedHeight(54)
        self._composer.setAcceptRichText(False)
        self._composer.setFont(QFont("Segoe UI", 10))
        self._composer.sendRequested.connect(self._on_send)

        self._send_btn = QToolButton(objectName="IconBtn")
        self._send_btn.setText("➤")
        self._send_btn.setFixedSize(36, 36)
        self._send_btn.clicked.connect(self._on_send)

        pill_layout.addWidget(self._plus_btn, 0)
        pill_layout.addWidget(self._composer, 1)
        pill_layout.addWidget(self._send_btn, 0)

        composer_row = QHBoxLayout()
        composer_row.setContentsMargins(28, 0, 28, 8)
        self._composer_pill.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        composer_row.addWidget(self._composer_pill, 1)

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

    def _maybe_autoscroll(self) -> None:
        bar = self._scroll.verticalScrollBar()
        near_bottom = (bar.maximum() - bar.value()) < 120
        if near_bottom:
            self._scroll_to_bottom()

    def _add_message(self, role: str, text: str) -> None:
        is_user = role == "user"
        msg = MessageWidget(text=text, is_user=is_user)
        msg.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        self._messages_layout.addWidget(msg)
        self._maybe_autoscroll()

    def _tick_thinking(self) -> None:
        if not self._thinking.isVisible():
            return
        self._thinking_dots = (self._thinking_dots + 1) % 4
        self._thinking.setText(self._thinking_base + ("." * self._thinking_dots))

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
                "Smart mode (local AI with Ollama):\n"
                "- Install: https://ollama.com\n"
                "- Pull a model:\n"
                "  ```bash\n"
                "  ollama pull qwen2.5-coder:7b\n"
                "  # or\n"
                "  ollama pull llama3.1:8b\n"
                "  ```\n"
                "- Ensure Ollama is running on http://localhost:11434\n"
                "- Optional env vars:\n"
                "  - BCD_OLLAMA_MODEL (default: qwen2.5-coder:7b)\n"
                "  - BCD_OLLAMA_URL (default: http://localhost:11434)\n\n"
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
        self._thinking_dots = 0
        self._thinking.setText(self._thinking_base)
        self._thinking.setVisible(True)
        self._thinking_timer.start()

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
        self._worker.finished.connect(self._on_worker_finished)
        self._worker.start()

    def _on_worker_finished(self) -> None:
        self._thinking_timer.stop()
        self._thinking.setVisible(False)
        self._send_btn.setDisabled(False)

    def _on_reply(self, reply: str) -> None:
        self._add_message("assistant", reply)
        self._conversations.add_assistant(reply)
