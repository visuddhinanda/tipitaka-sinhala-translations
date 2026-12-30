"""Protect literal paragraph numbers in translated text sent to WikiPali."""
import re

# Match Markdown ordered-list prefixes, including a number alone on a line.
_NUMBER = re.compile(r"^ {0,3}[0-9]{1,9}\.(?=[ \t]|\r?$)", re.MULTILINE)


def escape_paragraph_numbers(text: str) -> tuple[str, list[int]]:
    """Return Markdown and the offsets of just the inserted backslashes."""
    offsets = []

    def escape(match):
        offsets.append(match.end() - 1 + len(offsets))
        return match.group()[:-1] + r"\."

    return _NUMBER.sub(escape, text), offsets


def restore_paragraph_numbers(text: str, offsets: list[int]) -> str:
    """Keep any backslashes already present in the original text."""
    parts = []
    start = 0
    for pos in offsets:
        if pos < start or text[pos:pos + 2] != r"\.":
            raise ValueError(f"Unexpected paragraph marker at {pos}")
        parts.append(text[start:pos])
        start = pos + 1
    parts.append(text[start:])
    return "".join(parts)
