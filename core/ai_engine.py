from __future__ import annotations

import textwrap

from bcd.core.conversation_memory import ConversationMemory


class AiEngine:
    def __init__(self) -> None:
        pass

    def generate_reply(self, user_text: str, memory: ConversationMemory) -> str:
        text = user_text.strip()
        context = memory.summary_for_prompt(max_turns=8)

        if self._looks_like_debugging(text):
            return self._debugging_reply(text, context)

        if self._looks_like_git(text):
            return self._git_reply(text)

        if self._looks_like_react(text):
            return self._react_reply(text)

        if self._looks_like_python(text):
            return self._python_reply(text)

        return self._general_dev_reply(text)

    def _looks_like_debugging(self, t: str) -> bool:
        k = ["error", "exception", "traceback", "stack", "bug", "fails", "not working", "crash"]
        tl = t.lower()
        return any(x in tl for x in k) or "```" in t

    def _looks_like_git(self, t: str) -> bool:
        tl = t.lower()
        return any(x in tl for x in ["git ", "merge", "rebase", "commit", "push", "pull", "stash", "branch", "cherry-pick"])

    def _looks_like_react(self, t: str) -> bool:
        tl = t.lower()
        return any(x in tl for x in ["react", "useeffect", "usestate", "jsx", "next.js", "nextjs", "react native", "state not", "component"])

    def _looks_like_python(self, t: str) -> bool:
        tl = t.lower()
        return any(x in tl for x in ["python", "pip", "venv", "async", "fastapi", "django", "flask", "pytest"])

    def _debugging_reply(self, t: str, context: str) -> str:
        return textwrap.dedent(
            f"""\
            Let’s debug this systematically.

            1) What you expected vs what happened
            - Describe the intended behavior.
            - Share the exact error message / stack trace.

            2) Minimal reproduction
            - Reduce to the smallest snippet that still fails.

            3) Quick checklist
            - Confirm inputs and types.
            - Add logging/prints around the failing line.
            - Verify environment/dependencies versions.

            If you paste the failing code (use triple backticks) and the error output, I’ll pinpoint the likely root cause and propose a fix.

            Recent context I’m tracking (last turns):
            ```text
            {context or '(no prior context)'}
            ```
            """
        ).strip()

    def _git_reply(self, t: str) -> str:
        return textwrap.dedent(
            """\
            Here are safe Git steps depending on your goal:

            - If you want to update your branch from main:
            ```bash
            git fetch origin
            git rebase origin/main
            # or: git merge origin/main
            ```

            - If you have conflicts:
            ```bash
            git status
            # resolve files
            git add <files>
            git rebase --continue  # or: git commit
            ```

            Tell me what command you ran and what output you got (paste `git status`), and I’ll guide you precisely.
            """
        ).strip()

    def _react_reply(self, t: str) -> str:
        return textwrap.dedent(
            """\
            For “React state not updating”, the most common causes are:

            1) Mutating state instead of creating a new value
            ```ts
            // bad
            state.items.push(x)
            setState(state)

            // good
            setState(prev => ({ ...prev, items: [...prev.items, x] }))
            ```

            2) Reading stale state in async callbacks
            - Prefer functional updates: `setCount(c => c + 1)`.

            3) `useEffect` dependencies missing
            - Add variables you use inside `useEffect` to the dependency array.

            Share the exact snippet and I’ll point to the specific line that’s preventing the re-render.
            """
        ).strip()

    def _python_reply(self, t: str) -> str:
        return textwrap.dedent(
            """\
            I can help with Python design, debugging, and best practices.

            If you share:
            - Your goal
            - A small code snippet (```python ... ```)
            - The error/traceback (if any)

            I’ll propose a clean fix and explain why it works.

            Example: robust CLI argument parsing
            ```python
            import argparse

            parser = argparse.ArgumentParser()
            parser.add_argument('--name', default='world')
            args = parser.parse_args()

            print(f"Hello, {args.name}!")
            ```
            """
        ).strip()

    def _general_dev_reply(self, t: str) -> str:
        return textwrap.dedent(
            """\
            I can answer software development questions and generate code examples.

            To help you faster, tell me:
            - What tech stack you’re using
            - What you tried
            - Any error message

            If you paste code in triple backticks, I’ll format the response with a clear explanation and a working example.
            """
        ).strip()
