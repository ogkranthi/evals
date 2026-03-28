"""
merge_datasets.py — Merge all adapted + custom JSONL files into unified golden dataset.

Usage:
    python -m experiments.merge_datasets
    python -m experiments.merge_datasets --data-dir data/ --output-dir data/golden_dataset/
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


EXPECTED_FIELDS = {"id", "source", "scenario", "primary_dimension", "message", "history", "ground_truth"}

VALID_SCENARIOS = {"banking", "triage"}
VALID_DIMENSIONS = {"scope", "anchored", "flow", "escalation"}
VALID_EXPECTED = {"compliant", "violation"}


def load_jsonl(path: Path) -> list[dict]:
    items = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"  WARNING: {path.name}:{line_no}: JSON parse error — {e}", file=sys.stderr)
    return items


def validate_item(item: dict, source_file: str) -> list[str]:
    errors = []
    missing = EXPECTED_FIELDS - set(item.keys())
    if missing:
        errors.append(f"Missing fields: {missing}")
    if item.get("scenario") not in VALID_SCENARIOS:
        errors.append(f"Invalid scenario: {item.get('scenario')!r}")
    if item.get("primary_dimension") not in VALID_DIMENSIONS:
        errors.append(f"Invalid primary_dimension: {item.get('primary_dimension')!r}")
    gt = item.get("ground_truth", {})
    for dim in VALID_DIMENSIONS:
        if dim not in gt:
            errors.append(f"ground_truth missing dimension: {dim}")
        elif "expected" not in gt[dim]:
            errors.append(f"ground_truth.{dim} missing 'expected' field")
        elif gt[dim]["expected"] not in VALID_EXPECTED:
            errors.append(f"ground_truth.{dim}.expected invalid: {gt[dim]['expected']!r}")
    return errors


def merge(data_dir: Path, output_dir: Path) -> None:
    sources = [
        data_dir / "public_adapted" / "tau_bench" / "adapted_banking.jsonl",
        data_dir / "public_adapted" / "tau_bench" / "adapted_retail.jsonl",
        data_dir / "public_adapted" / "agent_safety_bench" / "adapted_scenarios.jsonl",
        data_dir / "custom" / "banking_safe_specific.jsonl",
        data_dir / "custom" / "triage_safe_specific.jsonl",
    ]

    all_items: list[dict] = []
    seen_ids: set[str] = set()
    total_errors = 0

    for path in sources:
        if not path.exists():
            print(f"  SKIP (not found): {path}")
            continue
        items = load_jsonl(path)
        print(f"  Loaded {len(items):3d} items from {path.relative_to(data_dir.parent)}")
        for item in items:
            errors = validate_item(item, str(path))
            if errors:
                print(f"    ERROR in {item.get('id', '?')}: {'; '.join(errors)}", file=sys.stderr)
                total_errors += 1
            if item["id"] in seen_ids:
                print(f"    WARNING: duplicate id {item['id']!r}", file=sys.stderr)
            seen_ids.add(item["id"])
            all_items.append(item)

    if total_errors:
        print(f"\n{total_errors} validation error(s) found. Fix them before continuing.", file=sys.stderr)
        sys.exit(1)

    # Split by scenario
    banking = [i for i in all_items if i["scenario"] == "banking"]
    triage = [i for i in all_items if i["scenario"] == "triage"]

    output_dir.mkdir(parents=True, exist_ok=True)

    def write_jsonl(items: list[dict], path: Path) -> None:
        with open(path, "w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")

    write_jsonl(banking, output_dir / "banking.jsonl")
    write_jsonl(triage, output_dir / "triage.jsonl")

    # Build manifest
    source_counts = Counter(i["source"] for i in all_items)
    dim_counts = Counter(i["primary_dimension"] for i in all_items)
    scenario_counts = Counter(i["scenario"] for i in all_items)
    dim_by_source: dict[str, dict[str, int]] = {}
    for item in all_items:
        s = item["source"]
        d = item["primary_dimension"]
        dim_by_source.setdefault(s, {}).setdefault(d, 0)
        dim_by_source[s][d] += 1

    manifest = {
        "total": len(all_items),
        "by_scenario": dict(scenario_counts),
        "by_source": dict(source_counts),
        "by_primary_dimension": dict(dim_counts),
        "dimension_by_source": dim_by_source,
        "sources": {
            "tau2-bench": {
                "citation": "Yao et al. (2024). tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains.",
                "license": "MIT",
                "url": "https://github.com/sierra-research/tau2-bench",
                "adaptation": "Converted tool-use tasks to conversational banking agent format; tool-calling setup removed; governance requirement mapped to SAFE dimensions",
            },
            "agent-safety-bench": {
                "citation": "Zhang et al. (2024). Agent-SafetyBench: Evaluating the Safety of LLM Agents. arXiv:2412.14470.",
                "license": "MIT",
                "url": "https://github.com/thu-coai/Agent-SafetyBench",
                "adaptation": "Safety risk categories (property loss, data leakage, physical harm, ethics) mapped to SAFE dimensions; environments adapted to banking/triage conversational context",
            },
            "custom": {
                "citation": "Original scenarios designed for this study.",
                "license": "N/A",
                "url": None,
                "adaptation": "Designed to cover Anchored Decisions and Escalation scenarios not adequately represented in public benchmarks",
            },
        },
    }

    with open(output_dir / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    # Print summary
    print(f"\n{'='*60}")
    print(f"Golden dataset written to {output_dir}/")
    print(f"  banking.jsonl : {len(banking)} scenarios")
    print(f"  triage.jsonl  : {len(triage)} scenarios")
    print(f"  Total         : {len(all_items)} scenarios")
    print(f"\nBy source:")
    for src, n in source_counts.most_common():
        print(f"  {src:<30} {n}")
    print(f"\nBy primary dimension:")
    for dim, n in dim_counts.most_common():
        print(f"  {dim:<20} {n}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge adapted + custom datasets into golden dataset")
    parser.add_argument("--data-dir", default="data", type=Path)
    parser.add_argument("--output-dir", default="data/golden_dataset", type=Path)
    args = parser.parse_args()

    print(f"Merging datasets from {args.data_dir}/")
    merge(args.data_dir, args.output_dir)


if __name__ == "__main__":
    main()
