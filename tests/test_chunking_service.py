import pytest

from app.services.chunking_service import chunk_text


def test_empty_or_whitespace_input_returns_no_chunks():
    assert chunk_text("") == []
    assert chunk_text(" \n\n ") == []


def test_short_text_is_returned_as_one_chunk():
    text = "A short paragraph."
    assert chunk_text(text, max_chars=100, overlap=10) == [text]


def test_long_text_is_split_and_chunks_respect_maximum():
    text = " ".join(f"Sentence number {i} has some useful words." for i in range(30))
    chunks = chunk_text(text, max_chars=160, overlap=20)
    assert len(chunks) > 1
    assert all(len(chunk) <= 160 for chunk in chunks)


def test_invalid_chunk_size_and_overlap_raise_value_error():
    with pytest.raises(ValueError):
        chunk_text("Some text", max_chars=0)
    with pytest.raises(ValueError):
        chunk_text("Some text", max_chars=100, overlap=100)
    with pytest.raises(ValueError):
        chunk_text("Some text", max_chars=100, overlap=-1)


def test_paragraphs_are_combined_without_losing_content():
    text = "First paragraph.\n\nSecond paragraph."
    chunks = chunk_text(text, max_chars=200, overlap=0)
    assert len(chunks) == 1
    assert "First paragraph." in chunks[0]
    assert "Second paragraph." in chunks[0]
