"""Dataset file handling — upload, parse, preview."""

import json
import csv
import io
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from ..config import UPLOAD_DIR


async def save_uploaded_file(file: UploadFile) -> tuple[str, str]:
    """Save an uploaded file and return (file_path, original_name)."""
    suffix = Path(file.filename).suffix
    unique_name = f"{uuid.uuid4().hex}{suffix}"
    file_path = str(UPLOAD_DIR / unique_name)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return file_path, file.filename


def parse_dataset(file_path: str) -> tuple[int, list[str], list[dict]]:
    """Parse a dataset file and return (row_count, fields, sample_rows).

    Supports JSONL and CSV formats.
    """
    path = Path(file_path)
    rows = []

    if path.suffix == ".jsonl":
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    elif path.suffix == ".csv":
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(dict(row))
    elif path.suffix == ".json":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                rows = data
            else:
                rows = [data]
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}. Use .jsonl, .csv, or .json")

    fields = list(rows[0].keys()) if rows else []
    row_count = len(rows)
    sample_rows = rows[:5]

    return row_count, fields, sample_rows


def delete_dataset_file(file_path: str) -> None:
    """Delete a dataset file from disk."""
    path = Path(file_path)
    if path.exists():
        path.unlink()
