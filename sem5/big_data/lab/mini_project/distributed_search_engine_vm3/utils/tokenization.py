import re

TOKEN_RE = re.compile(r"[^a-z0-9]+")


def tokenize(text: str | None) -> list[str]:
    """
    Convert text into lowercase alphanumeric tokens.

    Rules:
    - Convert to lowercase.
    - Split on non-alphanumeric characters.
    - Remove empty tokens.
    - No stopword removal or stemming.
    """
    if text is None:
        return []

    return [
        token
        for token in TOKEN_RE.split(str(text).lower())
        if token
    ]


def tokenize_document(title: str | None, text: str | None) -> list[str]:
    """
    Tokenize both title and body text.
    """
    combined_text = f"{title or ''} {text or ''}"
    return tokenize(combined_text)


def term_frequencies(tokens: list[str]) -> dict[str, int]:
    """
    Calculate the frequency of each unique term.
    """
    frequencies = {}

    for token in tokens:
        frequencies[token] = frequencies.get(token, 0) + 1

    return frequencies

