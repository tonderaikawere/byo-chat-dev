from __future__ import annotations

import uuid


class ConversationMemory:
    def __init__(self) -> None:
        self._sessions: dict[str, dict] = {}
        self.active_session_id: str = ""
        self.active_session_title: str = "New chat"

        self.create_new_session()

    def create_new_session(self) -> str:
        session_id = str(uuid.uuid4())
        self._sessions[session_id] = {"title": "New chat", "messages": []}
        self.active_session_id = session_id
        self.active_session_title = "New chat"
        return session_id

    def set_active_session(self, session_id: str) -> None:
        if session_id not in self._sessions:
            return
        self.active_session_id = session_id
        self.active_session_title = self._sessions[session_id]["title"]

    def get_active_messages(self) -> list[dict]:
        return list(self._sessions[self.active_session_id]["messages"])

    def get_active_messages_for_llm(self, max_turns: int = 20) -> list[dict]:
        msgs = self._sessions[self.active_session_id]["messages"]
        tail = msgs[-max_turns:]
        out: list[dict] = []
        for m in tail:
            role = m.get("role")
            if role not in ("user", "assistant"):
                continue
            out.append({"role": role, "content": m.get("content", "")})
        return out

    def add_user(self, content: str) -> None:
        self._sessions[self.active_session_id]["messages"].append(
            {"role": "user", "content": content}
        )

    def add_assistant(self, content: str) -> None:
        self._sessions[self.active_session_id]["messages"].append(
            {"role": "assistant", "content": content}
        )

    def clear_active(self) -> None:
        self._sessions[self.active_session_id]["messages"] = []
        self._sessions[self.active_session_id]["title"] = "New chat"
        self.active_session_title = "New chat"

    def set_active_title_from_first_user(self) -> None:
        msgs = self._sessions[self.active_session_id]["messages"]
        first_user = next((m for m in msgs if m["role"] == "user"), None)
        if not first_user:
            return
        title = (first_user["content"] or "New chat").strip().splitlines()[0]
        title = title[:40] + ("..." if len(title) > 40 else "")
        self._sessions[self.active_session_id]["title"] = title
        self.active_session_title = title

    def summary_for_prompt(self, max_turns: int = 10) -> str:
        msgs = self._sessions[self.active_session_id]["messages"]
        tail = msgs[-max_turns:]
        lines: list[str] = []
        for m in tail:
            role = "User" if m["role"] == "user" else "Assistant"
            lines.append(f"{role}: {m['content']}")
        return "\n".join(lines)
