from pathlib import Path

import fitz


class TextExtractionError(Exception):
    """Raised when document text extraction fails."""


def extract_text(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    suffix = path.suffix.lower()

    try:
        if suffix == ".pdf":
            text_parts = []

            with fitz.open(path) as pdf_document:
                if pdf_document.is_encrypted:
                    raise TextExtractionError(
                        "Password-protected PDFs are not supported."
                    )

                for page in pdf_document:
                    text_parts.append(page.get_text())

            extracted_text = "\n".join(text_parts)

        elif suffix == ".txt":
            extracted_text = path.read_text(encoding="utf-8-sig")

        else:
            raise TextExtractionError("Only PDF and TXT files are supported.")

        extracted_text = extracted_text.strip()

        if not extracted_text:
            raise TextExtractionError("No readable text found in the document.")

        return extracted_text

    except TextExtractionError:
        raise

    except (fitz.FileDataError, UnicodeDecodeError, OSError) as exc:
        raise TextExtractionError(f"Could not extract document text: {exc}") from exc
