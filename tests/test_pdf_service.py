import pymupdf
import pytest

from app.services.pdf_service import extract_pdf_text


def make_pdf_bytes(text="Automated PDF test content."):
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    data = document.tobytes()
    document.close()
    return data


def test_extracts_page_count_and_text_from_valid_pdf():
    page_count, extracted = extract_pdf_text(make_pdf_bytes())
    assert page_count == 1
    assert "Automated PDF test content." in extracted


def test_rejects_corrupted_pdf_bytes():
    with pytest.raises(ValueError, match="could not be opened or is corrupted"):
        extract_pdf_text(b"not a real pdf")


def test_rejects_pdf_with_no_extractable_text():
    document = pymupdf.open()
    document.new_page()
    data = document.tobytes()
    document.close()
    with pytest.raises(ValueError, match="No text could be extracted"):
        extract_pdf_text(data)
