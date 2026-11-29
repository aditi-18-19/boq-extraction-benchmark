"""Strict, transparent scoring for extracted BOQ fields."""

import json
from pathlib import Path
from typing import Any

from . import FIELDS


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def score(truth: list[dict], predictions: list[dict]) -> dict:
    """Score aligned JSON objects. Missing/extra rows count as incorrect."""
    if not truth:
        raise ValueError("Ground truth is empty")
    if len(predictions) != len(truth):
        raise ValueError(f"Expected {len(truth)} predictions; got {len(predictions)}")
    normalized = []
    json_valid = []
    for prediction in predictions:
        if "parsed" in prediction:
            parsed = prediction["parsed"]
            valid = isinstance(parsed, dict)
            normalized.append(parsed if valid else {})
            json_valid.append(valid)
        else:
            normalized.append(prediction)
            json_valid.append(True)
    field_accuracy = {
        field: sum(pred.get(field) == row.get(field) for row, pred in zip(truth, normalized)) / len(truth)
        for field in FIELDS
    }
    exact_rows = sum(all(pred.get(field) == row.get(field) for field in FIELDS)
                     for row, pred in zip(truth, normalized))
    return {
        "rows": len(truth),
        "json_validity_rate": sum(json_valid) / len(json_valid),
        "field_accuracy": field_accuracy,
        "mean_field_accuracy": sum(field_accuracy.values()) / len(FIELDS),
        "full_row_exact_accuracy": exact_rows / len(truth),
    }


def score_files(truth_path: Path, prediction_path: Path, output_path: Path) -> dict:
    truth = read_jsonl(truth_path)
    predictions = read_jsonl(prediction_path)
    result = score(truth, predictions)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
