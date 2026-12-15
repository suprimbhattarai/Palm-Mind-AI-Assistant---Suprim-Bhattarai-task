import pytest
import fitz

from app.services.text_extractor import (
    extract_text,
    TextExtractionError,
)


def test_extract_text_from_txt(tmp_path):
    file_path = tmp_path / "sample.txt"

    file_path.write_text(
        "Palm Mind AI Assistant extracts document text.",
        encoding="utf-8",
    )

    result = extract_text(str(file_path))

    assert "Palm Mind AI Assistant" in result


def test_extract_text_from_pdf(tmp_path):
    file_path = tmp_path / "sample.pdf"

    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text(
        (50, 50),
        "Palm Mind AI Assistant PDF test.",
    )
    pdf.save(file_path)
    pdf.close()

    result = extract_text(str(file_path))

    assert "Palm Mind AI Assistant" in result


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "sample.docx"
    file_path.write_text("Sample", encoding="utf-8")

    with pytest.raises(TextExtractionError):
        extract_text(str(file_path))


def test_empty_txt_file(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(TextExtractionError):
        extract_text(str(file_path))


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        extract_text("nonexistent.txt")
