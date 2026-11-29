# BOQ Extraction Benchmark

## Problem

This project measures when a small, locally fine-tuned language model is a better choice than hosted models for extracting structured bill-of-quantities (BOQ) line items. We compare field accuracy, valid JSON output, latency, and estimated cost on a held-out set of manually verified rows. The benchmark keeps source-document provenance and separates training and evaluation data by PDF to reduce leakage.

## Current status

The starter scaffold now has a first-pass corpus of 55 supplied PDF files (53 unique after exact-hash deduplication), covering 1,428 unique pages. Initial text inspection found 46 fully searchable PDFs, 5 mixed text/image PDFs, and 2 image-only PDFs. Tesseract OCR was run on 69 image-only pages in likely BOQ documents; 53 produced text and all OCR pages remain flagged for manual review. An initial scope pass marks 18 files as provisional India-focused building, road, bridge, maintenance, or public-infrastructure candidates, 6 as out of scope, and 31 for review in `data/sources.csv`. One 167-page image-only file is a general construction contract conditions manual, not a BOQ source, and is excluded from the candidate row set. These are triage counts, not a manual quality review; table layouts still need inspection. Source portal and download dates were not included with the archive and remain blank in `data/sources.csv`.

No verified labels, model runs, or measured results are present yet. Exact duplicate source files are retained for traceability and marked in the inventory. Results must be added only after running the benchmark; no performance claims are assumed.

## Project layout

```text
data/
  raw_pdfs/       Original source PDFs
  processed/      Extracted page text and review chunks
  ground_truth/   Manually verified rows and split assignments
notebooks/        Optional exploratory analysis
src/boq_benchmark/
results/          Run logs, comparison CSV, and chart
```

## Setup

Requires Python 3.10 or newer.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

Copy `.env.example` to `.env` only if using hosted APIs. Keep keys out of source control. A Kaggle account/GPU is optional; local CPU work can handle PDF extraction and scoring.

## Workflow

1. Source PDFs supplied for this first pass are in `data/raw_pdfs/`; record their portal and download date in `data/sources.csv` when known.
2. Page-level text for the supplied corpus is in `data/processed/`. Pages include a `text_origin` field (`embedded_text`, `tesseract_ocr`, or `none`) and OCR pages remain flagged for manual review.
3. Create labels from the source PDFs, not model output alone. Use `data/ground_truth/rows.jsonl` with one row per BOQ line and include `source_pdf`, `page`, and `split` (`train` or `eval`). Keep every PDF in one split.
4. Generate model predictions into JSONL files under `results/predictions/`, preserving one output per labeled row and recording model/prompt versions.
5. Run `python -m boq_benchmark score --truth data/ground_truth/rows.jsonl --predictions results/predictions/<run>.jsonl --output results/<run>_metrics.json`.
6. Compare runs only when they use the same evaluation rows and scoring rules. Record latency and actual API/GPU costs alongside the computed metrics.

## Label format

Each JSONL object has `item_no`, `description`, `unit`, `quantity`, `rate`, `amount`, `source_pdf`, `page`, and `split`. Missing extraction fields use JSON `null`; keep source units and numeric values as printed. `source_pdf`, `page`, and `split` are provenance/evaluation metadata, not extracted BOQ fields.

Example:

```json
{"item_no":"2.3","description":"Providing and laying M25 grade RCC...","unit":"cu.m","quantity":145.6,"rate":6200,"amount":902720,"source_pdf":"sample.pdf","page":4,"split":"train"}
```

## Metrics and limits

The scorer reports per-field exact accuracy, full-row exact accuracy, JSON validity, and the number of compared rows. To include invalid model outputs, store each prediction as a JSON object with `raw_output` and `parsed` fields; set `parsed` to `null` when parsing fails. Exact string comparison is intentionally strict; normalization should be specified and versioned before it is introduced. Latency and cost are recorded by inference runners because they cannot be inferred reliably from prediction text alone.

The benchmark's conclusions will only apply to the collected documents, labeling rules, model versions, prompts, and compute prices. OCR quality and document-level split leakage must be reported as limitations.

## Data provenance

See `data/sources.csv`. Only use documents that are publicly accessible or that you have permission to process. Preserve the original files and cite the portal/source in the provenance log.

## Interview walkthrough

To be completed after results exist: state the question, explain the document-level split and manual labels, compare measured quality/cost/latency, then describe failure cases and limitations.
