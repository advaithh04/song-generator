import re

_MIN_LENGTH = 5
_MAX_LENGTH = 2000

# Patterns that suggest the user wants to reproduce existing lyrics
_REPRODUCTION_PATTERNS = [
    r"reproduce\s+(?:exact|the\s+lyrics)",
    r"copy\s+(?:lyrics|the\s+song)",
    r"plagiar",
    r"identical\s+to",
    r"exact\s+copy\s+of",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in _REPRODUCTION_PATTERNS]


def is_safe_prompt(prompt: str) -> tuple[bool, str]:
    """Return (is_safe, reason). Reason is empty when safe."""
    stripped = prompt.strip()

    if len(stripped) < _MIN_LENGTH:
        return False, "Prompt is too short."

    if len(stripped) > _MAX_LENGTH:
        return False, f"Prompt exceeds {_MAX_LENGTH} characters. Please shorten it."

    for pattern in _COMPILED:
        if pattern.search(stripped):
            return False, "Requests to reproduce copyrighted lyrics are not supported."

    return True, ""
