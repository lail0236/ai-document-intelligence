from app.services.text_cleaner import clean_extracted_text


def test_normalizes_line_endings_and_whitespace():
    raw = "First\u00a0line\r\nsecond   line\u200b\r\n\r\nPage 2 of 3\r\nThird line"
    cleaned = clean_extracted_text(raw)
    assert cleaned == "First line second line\n\nThird line"


def test_preserves_paragraphs_and_list_items():
    raw = "Introduction\ncontinues here.\n\n- First item\n- Second item"
    cleaned = clean_extracted_text(raw)
    assert "Introduction continues here." in cleaned
    assert "- First item\n- Second item" in cleaned


def test_rejoins_hyphenated_line_break():
    assert clean_extracted_text("inter-\nnational") == "international"


def test_empty_input_returns_empty_string():
    assert clean_extracted_text("") == ""
