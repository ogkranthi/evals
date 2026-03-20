"""Utilities for displaying evaluation results."""

import json


def display_single_result(result: dict, evaluator_name: str = "") -> None:
    """Pretty-print a single evaluator result dict."""
    header = f"  [{evaluator_name}]" if evaluator_name else "  Result"
    print(header)
    for key, value in result.items():
        if isinstance(value, float):
            print(f"    {key}: {value:.4f}")
        else:
            print(f"    {key}: {value}")
    print()


def display_batch_results(results: dict) -> None:
    """Display the output of evaluate() — metrics summary + row-level results."""
    # Aggregate metrics
    metrics = results.get("metrics", {})
    if metrics:
        print("\n=== Aggregate Metrics ===")
        for key, value in sorted(metrics.items()):
            if isinstance(value, float):
                print(f"  {key}: {value:.4f}")
            else:
                print(f"  {key}: {value}")

    # Row-level results
    rows = results.get("rows", [])
    if rows:
        print(f"\n=== Row-Level Results ({len(rows)} rows) ===")
        for i, row in enumerate(rows):
            # Show query for context
            query = row.get("inputs.query", "")
            if query:
                print(f"\n  --- Row {i}: {query[:60]} ---")
            else:
                print(f"\n  --- Row {i} ---")
            for key, value in row.items():
                if key.startswith("inputs."):
                    continue  # skip echoed inputs
                # Show outputs (scores) with cleaner key names
                display_key = key.removeprefix("outputs.")
                if isinstance(value, float):
                    print(f"    {display_key}: {value:.4f}")
                else:
                    print(f"    {display_key}: {value}")


def compare_results(results_list: list[dict], labels: list[str]) -> None:
    """Side-by-side comparison of multiple evaluation runs."""
    print("\n=== Comparison ===")
    # Collect all metric keys
    all_keys = set()
    for r in results_list:
        all_keys.update(r.get("metrics", {}).keys())

    # Header
    header = f"  {'Metric':<40}" + "".join(f"{label:<20}" for label in labels)
    print(header)
    print("  " + "-" * (40 + 20 * len(labels)))

    for key in sorted(all_keys):
        row = f"  {key:<40}"
        for r in results_list:
            val = r.get("metrics", {}).get(key, "—")
            if isinstance(val, float):
                row += f"{val:<20.4f}"
            else:
                row += f"{str(val):<20}"
        print(row)


def results_to_dataframe(results: dict):
    """Convert evaluate() results to a pandas DataFrame (if pandas is available)."""
    try:
        import pandas as pd
    except ImportError:
        print("pandas is required for DataFrame output. Install with: pip install pandas")
        return None

    rows = results.get("rows", [])
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows)
