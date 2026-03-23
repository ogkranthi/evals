"""Helpers for loading and validating evaluation datasets."""

import json
from pathlib import Path


def load_jsonl(filepath: str | Path) -> list[dict]:
    """Load a JSONL file into a list of dicts."""
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"Data file not found: {filepath}")

    rows = []
    with open(filepath, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON on line {i} of {filepath}: {e}")
    return rows


def validate_data(data: list[dict], required_fields: list[str]) -> None:
    """Validate that every row contains the required fields."""
    for i, row in enumerate(data):
        missing = [f for f in required_fields if f not in row]
        if missing:
            raise ValueError(
                f"Row {i} is missing required fields: {missing}. "
                f"Available fields: {list(row.keys())}"
            )


def print_data_summary(data: list[dict]) -> None:
    """Print a quick summary of a dataset."""
    if not data:
        print("  (empty dataset)")
        return
    print(f"  Rows: {len(data)}")
    print(f"  Fields: {list(data[0].keys())}")
    print(f"  Sample row: {json.dumps(data[0], indent=2)[:200]}...")
