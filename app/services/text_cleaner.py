import re


PAGE_NUMBER_PATTERN = re.compile(
    r"^(?:page\s*)?\d+(?:\s*(?:of|/)\s*\d+)?$",
    re.IGNORECASE,
)


def clean_extracted_text(raw_text: str) -> str:
    """Clean common PDF extraction artifacts while preserving paragraph structure."""

    if not raw_text:
        return ""

    # Normalize line endings and common whitespace.
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ")  # non-breaking spaces
    text = text.replace("\u200b", "")   # zero-width spaces
    text = text.replace("\ufeff", "")   # BOM

    lines = [line.strip() for line in text.split("\n")]

    # Remove empty lines that are excessive and lines containing only page numbers.
    filtered_lines = []
    for line in lines:
        if PAGE_NUMBER_PATTERN.fullmatch(line):
            continue
        filtered_lines.append(line)

    # Collapse runs of blank lines into a single paragraph break.
    normalized_lines = []
    previous_blank = False
    for line in filtered_lines:
        is_blank = not line
        if is_blank:
            if not previous_blank:
                normalized_lines.append("")
            previous_blank = True
        else:
            # Normalize spaces/tabs within each non-empty line.
            line = re.sub(r"[ \t]+", " ", line)
            normalized_lines.append(line)
            previous_blank = False

    # Join lines within paragraphs. Preserve blank lines as paragraph boundaries.
    paragraphs = []
    current_lines = []

    for line in normalized_lines:
        if not line:
            if current_lines:
                paragraphs.append(current_lines)
                current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        paragraphs.append(current_lines)

    cleaned_paragraphs = []
    for paragraph_lines in paragraphs:
        joined = paragraph_lines[0]

        for next_line in paragraph_lines[1:]:
            # If a word was split with a hyphen at the end of a line, rejoin it.
            if joined.endswith("-") and next_line and next_line[0].islower():
                joined = joined[:-1] + next_line
            # Keep likely list items, headings, and lines ending in punctuation
            # from being indiscriminately merged.
            elif (
                joined.endswith((".", "!", "?", ":", ";"))
                or next_line.startswith(("-", "•", "*"))
                or re.match(r"^\d+[.)]\s", next_line)
            ):
                joined += "\n" + next_line
            else:
                joined += " " + next_line

        cleaned_paragraphs.append(joined.strip())

    result = "\n\n".join(cleaned_paragraphs)

    # Final whitespace normalization.
    result = re.sub(r"[ \t]+\n", "\n", result)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()
