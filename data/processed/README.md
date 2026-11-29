# Page text files

Each PDF has a JSONL file with one record per page. Fields are:

- `source_pdf`: original PDF filename
- `page`: 1-based page number
- `text`: extracted or OCR text
- `text_origin`: `embedded_text`, `tesseract_ocr`, or `none`
- `needs_ocr_review`: true for image pages/OCR output or pages without usable text

The first-pass files came from the supplied PDF archive. Tesseract OCR was run on 69 image-only pages in the candidate BOQs. OCR output is unverified and should be checked against the source PDF before labeling. Exact duplicate PDFs have their own JSONL files for traceability; see `data/sources.csv` to find the canonical file.
