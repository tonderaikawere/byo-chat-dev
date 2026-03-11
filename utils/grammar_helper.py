from __future__ import annotations

import re


_COMMON_FIXES = {
    "pls": "please",
    "plz": "please",
    "u": "you",
    "ur": "your",
    "dont": "don't",
    "cant": "can't",
    "wont": "won't",
    "recieve": "receive",
    "teh": "the",
    "js": "javascript",
    "ts": "typescript",
    "nextjs": "next.js",
    "use effect": "useEffect",
    "use state": "useState",
}


def normalize_user_text(text: str) -> str:
    """Lightweight normalization so bad grammar/typos still map to intent.

    This doesn't try to 'correct' the user, it just improves downstream matching.
    """

    t = text.strip()
    t = re.sub(r"\s+", " ", t)

    lower = t.lower()

    for k, v in _COMMON_FIXES.items():
        lower = re.sub(rf"\b{re.escape(k)}\b", v, lower)

    lower = lower.replace("state not update", "state not updating")
    lower = lower.replace("how fix", "how to fix")

    return lower
