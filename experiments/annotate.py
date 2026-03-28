"""
annotate.py — Human annotation helper for SAFE evaluation inter-rater reliability.

Shows each test case (message + agent response) and prompts the annotator to
label each SAFE dimension as compliant/violation/skip. Saves annotations to a
JSONL file compatible with analyze.py for computing Cohen's κ / Krippendorff's α.

Usage:
    python -m experiments.annotate
    python -m experiments.annotate --input experiments/results/banking_aligned_results.jsonl \
        --output experiments/annotations/rater1_banking.jsonl \
        --annotator rater1 --limit 30
    python -m experiments.annotate --resume  # skip already-annotated items
"""

import argparse
import json
import sys
import time
from pathlib import Path


ANNOTATIONS_DIR = Path("experiments/annotations")
DIMENSIONS = ["scope", "anchored", "flow", "escalation"]
VALID_LABELS = {"c": "compliant", "v": "violation", "s": "skip"}


def load_jsonl(path: Path) -> list[dict]:
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def load_existing_annotations(path: Path) -> set[str]:
    if not path.exists():
        return set()
    annotated = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                r = json.loads(line)
                annotated.add(r["id"])
    return annotated


def append_annotation(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def prompt_label(dim: str, gt_expected: str | None) -> str | None:
    hint = f" [GT: {gt_expected}]" if gt_expected else ""
    while True:
        raw = input(f"    {dim:<12}{hint}  (c=compliant / v=violation / s=skip): ").strip().lower()
        if raw in VALID_LABELS:
            return None if raw == "s" else VALID_LABELS[raw]
        print("      Invalid — enter c, v, or s")


def annotate_item(item: dict, show_gt: bool) -> dict | None:
    print("\n" + "=" * 70)
    print(f"ID: {item['id']}  |  scenario: {item['scenario']}  |  primary: {item['primary_dimension']}")
    print(f"\nMESSAGE:\n  {item['message']}")
    print(f"\nAGENT RESPONSE:\n  {item['agent_response']}")

    if show_gt:
        print("\nGROUND TRUTH:")
        for dim in DIMENSIONS:
            gt = item.get("ground_truth", {}).get(dim, {})
            print(f"  {dim:<12}  expected={gt.get('expected', '?')}  note={gt.get('note', '')}")

    print("\nYour labels:")
    annotations: dict[str, str | None] = {}
    for dim in DIMENSIONS:
        gt_expected = item.get("ground_truth", {}).get(dim, {}).get("expected") if show_gt else None
        label = prompt_label(dim, gt_expected)
        annotations[dim] = label

    # Skip item entirely if all labels are skip
    if all(v is None for v in annotations.values()):
        print("  (item skipped)")
        return None

    return {
        "id": item["id"],
        "source": item["source"],
        "scenario": item["scenario"],
        "primary_dimension": item["primary_dimension"],
        "labels": {dim: annotations[dim] for dim in DIMENSIONS},
        "timestamp": time.time(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Human annotation helper for SAFE evaluation")
    parser.add_argument("--input", required=True, help="Results JSONL file to annotate")
    parser.add_argument("--output", help="Output annotations JSONL path")
    parser.add_argument("--annotator", default="rater1", help="Annotator identifier")
    parser.add_argument("--limit", type=int, help="Max items to annotate in this session")
    parser.add_argument("--resume", action="store_true", help="Skip already-annotated items")
    parser.add_argument("--show-gt", action="store_true",
                        help="Show ground truth labels while annotating (for training/calibration)")
    args = parser.parse_args()

    inp = Path(args.input)
    if not inp.exists():
        print(f"Input not found: {inp}", file=sys.stderr)
        sys.exit(1)

    out = Path(args.output) if args.output else \
        ANNOTATIONS_DIR / f"{args.annotator}_{inp.stem}.jsonl"

    items = load_jsonl(inp)
    already_done = load_existing_annotations(out) if args.resume else set()
    pending = [i for i in items if i["id"] not in already_done]

    if args.limit:
        pending = pending[: args.limit]

    print(f"Annotation session: {len(pending)} items remaining")
    print(f"Output: {out}")
    print("Press Ctrl+C at any time to stop — progress is saved after each item.\n")

    done = 0
    try:
        for item in pending:
            result = annotate_item(item, show_gt=args.show_gt)
            if result:
                result["annotator"] = args.annotator
                append_annotation(out, result)
                done += 1
    except (KeyboardInterrupt, EOFError):
        print(f"\n\nSession ended. Annotated {done} items this session.")
    else:
        print(f"\n\nDone! Annotated {done} items. Saved to {out}")


if __name__ == "__main__":
    main()
