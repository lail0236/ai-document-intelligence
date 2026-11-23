import fitz  # PyMuPDF


def extract_pdf_text(pdf_bytes: bytes) -> tuple[int, str]:
    """Extract text from PDF bytes and return page count and text."""

    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError("The PDF could not be opened or is corrupted.") from exc

    if document.is_encrypted:
        document.close()
        raise ValueError("Password-protected PDFs are not supported yet.")

    page_count = len(document)
    text_parts = []

    for page in document:
        text_parts.append(page.get_text("text"))

    document.close()

    extracted_text = "\n\n".join(text_parts).strip()

    if not extracted_text:
        raise ValueError(
            "No text could be extracted. This may be a scanned PDF; OCR support will be added later."
        )

    return page_count, extracted_text
