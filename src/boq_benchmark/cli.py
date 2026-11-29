"""Command line entry point."""

import argparse
import json
from pathlib import Path

from .extract import extract_directory
from .score import score_files


def main() -> None:
    parser = argparse.ArgumentParser(prog="boq-benchmark")
    commands = parser.add_subparsers(dest="command", required=True)
    extract = commands.add_parser("extract", help="Extract page text from PDFs")
    extract.add_argument("--source", type=Path, default=Path("data/raw_pdfs"))
    extract.add_argument("--output", type=Path, default=Path("data/processed"))
    score = commands.add_parser("score", help="Score JSONL predictions against labels")
    score.add_argument("--truth", type=Path, required=True)
    score.add_argument("--predictions", type=Path, required=True)
    score.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "extract":
        print(f"Extracted {extract_directory(args.source, args.output)} PDF(s)")
    else:
        print(json.dumps(score_files(args.truth, args.predictions, args.output), indent=2))
