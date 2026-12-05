"""Extract plain text from uploaded PDF and TXT files."""
from __future__ import annotations

import io

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from . import config


class UnsupportedFile(ValueError):
    """Raised when a file can't be read; the message is safe to show the user."""


def extract_text(name: str, data: bytes) -> str:
    if len(data) > config.MAX_UPLOAD_MB * 1024 * 1024:
        raise UnsupportedFile(f"{name} is larger than {config.MAX_UPLOAD_MB} MB.")

    lower = name.lower()
    if lower.endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise UnsupportedFile(f"{name} is password protected.")
            text = "\n\n".join((page.extract_text() or "") for page in reader.pages)
        except PyPdfError as exc:
            raise UnsupportedFile(f"{name} could not be read as a PDF ({exc}).") from exc
    elif lower.endswith(".txt"):
        text = data.decode("utf-8", errors="replace")
    else:
        raise UnsupportedFile(f"{name}: only PDF and TXT files are supported.")

    text = text.strip()
    if not text:
        raise UnsupportedFile(f"{name} has no extractable text (scanned PDFs need OCR).")
    return text


def build_context(documents: list[dict], budget: int = config.MAX_DOC_CHARS) -> str:
    """Format documents for the system prompt, truncating to `budget` characters in total."""
    parts: list[str] = []
    remaining = budget
    for doc in documents:
        if remaining <= 0:
            parts.append(f'[Document "{doc["filename"]}" omitted: context limit reached.]')
            continue
        body = doc["content"][:remaining]
        note = " (truncated)" if len(body) < len(doc["content"]) else ""
        parts.append(f'--- Document: {doc["filename"]}{note} ---\n{body}')
        remaining -= len(body)
    return "\n\n".join(parts)
