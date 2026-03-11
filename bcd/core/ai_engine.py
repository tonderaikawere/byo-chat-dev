from __future__ import annotations

import os
import textwrap
import time
from typing import Any

import requests

from bcd.core.conversation_memory import ConversationMemory


class AiEngine:
    def __init__(self) -> None:
        self._ollama_base_url = os.environ.get("BCD_OLLAMA_URL", "http://localhost:11434")
        self._ollama_model = os.environ.get("BCD_OLLAMA_MODEL", "qwen2.5-coder:7b")
        self._ollama_timeout_s = float(os.environ.get("BCD_OLLAMA_TIMEOUT", "35"))
        self._preflight_timeout_s = float(os.environ.get("BCD_OLLAMA_PREFLIGHT_TIMEOUT", "2.5"))

        self._preflight_ok_until: float = 0.0

        self._system_prompt = (
            "You are Byo Chat Dev (BCD), a professional AI developer assistant. "
            "You can answer any English dialog question. Be concise, correct, and helpful. "
            "When the user asks software questions, provide practical steps and code examples. "
            "Format code in triple backticks with an appropriate language tag. "
            "If you are uncertain, say what you need to proceed."
        )

    def generate_reply(self, user_text: str, memory: ConversationMemory) -> str:
        text = user_text.strip()

        # Prefer local LLM via Ollama.
        try:
            return self._ollama_chat(text, memory)
        except Exception:
            # Graceful fallback if Ollama isn't running or the model isn't available.
            return self._fallback_reply(text, memory)

    def _ollama_chat(self, user_text: str, memory: ConversationMemory) -> str:
        url = self._ollama_base_url.rstrip("/") + "/api/chat"

        # Fast preflight so the UI doesn't hang on long network timeouts.
        now = time.time()
        if now > self._preflight_ok_until and not self._ollama_preflight_ok():
            raise RuntimeError("Ollama not reachable")
        self._preflight_ok_until = now + 15.0

        messages: list[dict[str, str]] = [{"role": "system", "content": self._system_prompt}]
        messages.extend(memory.get_active_messages_for_llm(max_turns=20))
        messages.append({"role": "user", "content": user_text})

        payload: dict[str, Any] = {
            "model": self._ollama_model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.4,
                "num_ctx": 4096,
            },
        }

        try:
            r = requests.post(url, json=payload, timeout=self._ollama_timeout_s)
            r.raise_for_status()
            data = r.json()
        except requests.Timeout as e:
            raise RuntimeError("Ollama request timed out") from e
        except requests.RequestException as e:
            raise RuntimeError("Ollama request failed") from e

        msg = (data.get("message") or {}).get("content")
        if not isinstance(msg, str) or not msg.strip():
            raise RuntimeError("Empty response from Ollama")
        return msg.strip()

    def _ollama_preflight_ok(self) -> bool:
        # /api/tags is cheap and confirms the server is up.
        try:
            tags_url = self._ollama_base_url.rstrip("/") + "/api/tags"
            r = requests.get(tags_url, timeout=self._preflight_timeout_s)
            return r.status_code == 200
        except requests.RequestException:
            return False

    def _fallback_reply(self, t: str, memory: ConversationMemory) -> str:
        return textwrap.dedent(
            """\
            I’m running in offline fallback mode (local model not connected or too slow).

            To enable a very smart assistant with full English dialog support using Ollama:

            1) Install Ollama
            - https://ollama.com

            2) Pull a model (recommended)
            ```bash
            ollama pull qwen2.5-coder:7b
            # or
            ollama pull llama3.1:8b
            ```

            3) Run Ollama (it should listen on http://localhost:11434)
            ```bash
            ollama serve
            ```

            4) Optional: configure BCD
            - Set env var `BCD_OLLAMA_MODEL` (default: qwen2.5-coder:7b)
            - Set env var `BCD_OLLAMA_URL` (default: http://localhost:11434)
            - Set env var `BCD_OLLAMA_TIMEOUT` (default: 35 seconds)

            If responses are slow, try a smaller model:
            ```bash
            ollama pull qwen2.5-coder:1.5b
            # or
            ollama pull llama3.2:3b
            ```
            Then set:
            - `BCD_OLLAMA_MODEL=qwen2.5-coder:1.5b`

            Ask your question again once Ollama is running.
            """
        ).strip()
