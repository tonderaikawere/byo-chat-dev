from __future__ import annotations

import re

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QGuiApplication
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)


_CODE_BLOCK_RE = re.compile(r"```(?P<lang>[a-zA-Z0-9_-]+)?\n(?P<code>.*?)\n```", re.DOTALL)


class CodeBlockWidget(QFrame):
    def __init__(self, code: str, lang: str | None) -> None:
        super().__init__()
        self._code = code

        self.setStyleSheet(
            "QFrame { background: #0b1220; border: 1px solid #1f2937; border-radius: 10px; }"
            "QPushButton { background: #334155; border-radius: 8px; padding: 6px 10px; }"
            "QPushButton:hover { background: #475569; }"
        )

        header = QHBoxLayout()
        header.setContentsMargins(10, 10, 10, 0)

        lang_label = QLabel((lang or "code").lower())
        lang_label.setStyleSheet("color: #94a3b8;")

        copy_btn = QPushButton("Copy")
        copy_btn.clicked.connect(self._copy)

        header.addWidget(lang_label, 1)
        header.addWidget(copy_btn, 0)

        view = QTextBrowser()
        view.setOpenExternalLinks(True)
        view.setStyleSheet("QTextBrowser { border: none; background: transparent; padding: 10px; }")
        view.setFont(QFont("Cascadia Mono", 10))

        escaped = (
            self._code.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        view.setHtml(f"<pre style='white-space: pre-wrap; margin: 0'>{escaped}</pre>")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 10)
        layout.setSpacing(6)
        layout.addLayout(header)
        layout.addWidget(view)

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(self._code)


class MessageWidget(QWidget):
    def __init__(self, text: str, is_user: bool) -> None:
        super().__init__()

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(10)

        if is_user:
            outer.addStretch(1)

            bubble = QFrame()
            bubble.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
            bubble.setStyleSheet(
                "QFrame { background: #2f2f2f; border: 1px solid #3a3a3a; border-radius: 18px; padding: 12px 14px; }"
            )

            content_layout = QVBoxLayout(bubble)
            content_layout.setContentsMargins(12, 10, 12, 10)
            content_layout.setSpacing(10)
            _populate_content(content_layout, text)

            outer.addWidget(bubble, 0)
            return

        # Assistant (ChatGPT-like): avatar + flat row
        avatar = QLabel("BCD")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setFixedSize(34, 34)
        avatar.setStyleSheet(
            "QLabel { background: #1f1f1f; border: 1px solid #2a2a2a; border-radius: 17px; "
            "color: #e5e7eb; font-weight: 700; }"
        )

        # ChatGPT-like assistant message: flat, no bubble
        content = QWidget()
        content.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 2, 0, 2)
        content_layout.setSpacing(10)
        _populate_content(content_layout, text)

        outer.addWidget(avatar, 0, Qt.AlignmentFlag.AlignTop)
        outer.addWidget(content, 1)
        outer.addStretch(0)


def _populate_content(layout: QVBoxLayout, text: str) -> None:
    parts = _split_text_and_code(text)
    for part in parts:
        if part["type"] == "text":
            label = QLabel(part["content"])
            label.setWordWrap(True)
            label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            label.setStyleSheet("color: #e5e7eb; line-height: 1.35;")
            layout.addWidget(label)
        else:
            layout.addWidget(CodeBlockWidget(part["code"], part.get("lang")))


def _split_text_and_code(text: str) -> list[dict]:
    out: list[dict] = []
    pos = 0

    for m in _CODE_BLOCK_RE.finditer(text):
        if m.start() > pos:
            chunk = text[pos : m.start()].strip("\n")
            if chunk.strip():
                out.append({"type": "text", "content": chunk})

        out.append(
            {
                "type": "code",
                "lang": (m.group("lang") or "").strip() or None,
                "code": (m.group("code") or "").rstrip(),
            }
        )
        pos = m.end()

    tail = text[pos:].strip("\n")
    if tail.strip():
        out.append({"type": "text", "content": tail})

    return out
