import re


def format_lyrics(raw: str, formatting: str = "section_headers") -> str:
    """Post-process complete lyrics for display.

    Args:
        raw: The raw lyrics string from the model.
        formatting: One of 'section_headers', 'markdown', 'compact', 'plain'.
    """
    text = raw.strip()

    if formatting == "markdown":
        # Convert [Section Name] to ## Section Name
        text = re.sub(r"\[([^\]]+)\]", r"## \1", text)

    elif formatting == "compact":
        # Collapse multiple blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

    elif formatting == "plain":
        # Remove all section labels
        text = re.sub(r"\[[^\]]+\]\n?", "", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

    else:
        # section_headers (default): keep labels as-is
        text = re.sub(r"\n{3,}", "\n\n", text)

    return text
