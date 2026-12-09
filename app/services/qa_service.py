import re


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "could",
    "did", "do", "does", "for", "from", "how", "i", "in", "is", "it",
    "me", "of", "on", "or", "please", "should", "the", "their", "there",
    "these", "they", "this", "to", "was", "we", "what", "when", "where",
    "which", "who", "why", "will", "with", "would", "you", "your",
}

SYNONYMS = {
    "submitted": "submit",
    "submitting": "submit",
    "submission": "submit",
    "files": "file",
    "documents": "document",
    "requirements": "requirement",
}


def _tokens(text: str) -> set[str]:
    raw = re.findall(r"[A-Za-z0-9]+(?:[.'-][A-Za-z0-9]+)*", text.lower())
    result = set()
    for token in raw:
        token = token.strip(".")
        if len(token) <= 1 or token in STOP_WORDS:
            continue
        result.add(SYNONYMS.get(token, token))
    return result


def _content_units(text: str) -> list[tuple[str, str]]:
    """
    Return (kind, text) units. Consecutive numbered/bulleted lines are kept
    together so a list such as a submission checklist is never fragmented.
    """
    lines = text.splitlines()
    units: list[tuple[str, str]] = []
    paragraph: list[str] = []
    list_block: list[str] = []

    def flush_paragraph():
        nonlocal paragraph
        value = " ".join(line.strip() for line in paragraph if line.strip()).strip()
        if value:
            # Split prose paragraphs into sentence candidates, but retain
            # headings/short labels as part of their paragraph.
            pieces = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", value)
            units.extend(("sentence", piece.strip()) for piece in pieces if piece.strip())
        paragraph = []

    def flush_list():
        nonlocal list_block
        value = "\n".join(line.strip() for line in list_block if line.strip())
        if value:
            units.append(("list", value))
        list_block = []

    for line in lines:
        stripped = line.strip()
        is_list_item = bool(re.match(r"^(?:\d+[.)]|[-•*])\s+", stripped))
        if is_list_item:
            flush_paragraph()
            list_block.append(stripped)
        elif not stripped:
            flush_paragraph()
            flush_list()
        else:
            if list_block:
                # A short continuation line belongs to the preceding list item.
                if len(stripped) < 180 and not re.match(r"^[A-Z][^.!?]{0,55}:$", stripped):
                    list_block[-1] += " " + stripped
                else:
                    flush_list()
                    paragraph.append(stripped)
            else:
                paragraph.append(stripped)

    flush_paragraph()
    flush_list()
    return units


def _relevance_score(question_terms: set[str], unit: str, semantic_score: float, kind: str) -> float:
    unit_terms = _tokens(unit)
    if not unit_terms:
        return -1.0
    overlap = question_terms & unit_terms
    coverage = len(overlap) / max(1, len(question_terms))
    precision = len(overlap) / max(1, len(unit_terms))
    # Keep semantic retrieval important, while rewarding direct term matches.
    score = (semantic_score * 0.45) + (coverage * 0.40) + (precision * 0.15)
    if kind == "list" and ({"submit", "file", "document"} & unit_terms):
        score += 0.12
    # Dates and isolated administrative metadata rarely answer content questions.
    if re.search(r"\b(due|deadline)\b", unit, re.I) and not ({"due", "deadline", "date"} & question_terms):
        score -= 0.18
    return score


def build_extractive_answer(
    question: str,
    ranked_chunks: list[tuple[float, str]],
) -> tuple[str, list[str]]:
    """
    Assemble a grounded extractive answer. Numbered and bulleted lists are
    preserved as complete blocks; prose is selected at sentence level.
    """
    question_terms = _tokens(question)
    candidates: list[tuple[float, str, str]] = []
    seen: set[str] = set()

    for semantic_score, chunk_text in ranked_chunks:
        for kind, unit in _content_units(chunk_text):
            normalized = re.sub(r"\s+", " ", unit).casefold()
            if len(normalized) < 12 or normalized in seen:
                continue
            seen.add(normalized)
            score = _relevance_score(question_terms, unit, semantic_score, kind)
            # Reject weak matches instead of presenting unrelated retrieved text.
            # This threshold combines semantic similarity with direct lexical relevance.
            if score >= 0.20:
                candidates.append((score, kind, unit))

    candidates.sort(key=lambda item: item[0], reverse=True)
    if not candidates:
        return "", []

    # If a relevant list is found, retain it intact and avoid mixing in
    # loosely related snippets from other chunks.
    chosen: list[tuple[str, str]] = []
    best_list = next((item for item in candidates if item[1] == "list" and item[0] >= 0.20), None)
    if best_list:
        chosen.append((best_list[1], best_list[2]))
        # Add only a small number of directly relevant explanatory sentences.
        for item in candidates:
            if item is best_list:
                continue
            if item[1] == "sentence" and item[0] >= max(0.20, best_list[0] * 0.72):
                chosen.append((item[1], item[2]))
            if len(chosen) >= 3:
                break
    else:
        chosen = [(kind, unit) for _, kind, unit in candidates[:5]]

    parts = []
    selected_text = []
    for kind, unit in chosen:
        selected_text.append(unit)
        if kind == "list":
            parts.append(unit)
        else:
            parts.append(f"- {unit}")

    answer = "Based on the document:\n\n" + "\n\n".join(parts)
    return answer, selected_text
