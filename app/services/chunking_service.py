from __future__ import annotations

import re

DEFAULT_CHUNK_SIZE = 1000
DEFAULT_OVERLAP = 150


def _split_long_text(text: str, max_chars: int) -> list[str]:
    """Split long text at sentence/word boundaries, using a hard fallback."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    pieces: list[str] = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        if len(sentence) > max_chars:
            if current:
                pieces.append(current)
                current = ""
            words = sentence.split()
            word_piece = ""
            for word in words:
                candidate = f"{word_piece} {word}".strip()
                if len(candidate) <= max_chars:
                    word_piece = candidate
                else:
                    if word_piece:
                        pieces.append(word_piece)
                    if len(word) > max_chars:
                        pieces.extend(word[i:i + max_chars] for i in range(0, len(word), max_chars))
                        word_piece = ""
                    else:
                        word_piece = word
            if word_piece:
                pieces.append(word_piece)
            continue

        candidate = f"{current} {sentence}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                pieces.append(current)
            current = sentence

    if current:
        pieces.append(current)
    return pieces


def chunk_text(
    text: str,
    max_chars: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_OVERLAP,
) -> list[str]:
    """Create paragraph-aware chunks with overlap and no intentional text loss.

    The non-overlapping core of each chunk is limited to max_chars-overlap,
    allowing the preceding core's tail to be added without exceeding max_chars.
    """
    if not text or not text.strip():
        return []
    if max_chars <= 0:
        raise ValueError("max_chars must be greater than zero")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap must be non-negative and smaller than max_chars")

    core_limit = max_chars - overlap - 2 if overlap else max_chars
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    units: list[str] = []
    for paragraph in paragraphs:
        units.extend(
            [paragraph] if len(paragraph) <= core_limit
            else _split_long_text(paragraph, core_limit)
        )

    cores: list[str] = []
    current = ""
    for unit in units:
        candidate = f"{current}\n\n{unit}".strip() if current else unit
        if len(candidate) <= core_limit:
            current = candidate
        else:
            if current:
                cores.append(current)
            current = unit

    if current:
        cores.append(current)

    if overlap == 0 or len(cores) <= 1:
        return cores

    chunks = [cores[0]]
    for index, core in enumerate(cores[1:], start=1):
        previous_core = cores[index - 1]
        tail = previous_core[-overlap:].strip()
        combined = f"{tail}\n\n{core}".strip() if tail else core
        chunks.append(combined)

    return chunks
