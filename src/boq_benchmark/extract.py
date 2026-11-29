"""Extract searchable text page by page from source PDFs."""

import json
from pathlib import Path

import pdfplumber


def extract_pdf(pdf_path: Path) -> list[dict]:
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text(layout=True) or ""
            has_embedded_text = bool((page.extract_text() or "").strip())
            pages.append({
                "source_pdf": pdf_path.name,
                "page": page_number,
                "text": text,
                "needs_ocr_review": not has_embedded_text,
                "text_origin": "embedded_text" if has_embedded_text else "none",
            })
    return pages


def extract_directory(source: Path, destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)
    count = 0
    for pdf_path in sorted(source.glob("*.pdf")):
        output = destination / f"{pdf_path.stem}.jsonl"
        with output.open("w", encoding="utf-8") as stream:
            for page in extract_pdf(pdf_path):
                stream.write(json.dumps(page, ensure_ascii=False) + "\n")
        count += 1
    return count
