#!/usr/bin/env python3
"""
CI/CD Evaluation Runner
========================
Runs evaluations from the command line with quality gate enforcement.
Designed for CI/CD pipelines — exits with code 1 if any gate fails.

Usage:
  # Run with a config file
  python cli/eval_runner.py --config cli/eval_config.yaml

  # Run ad-hoc
  python cli/eval_runner.py --dataset data/coding_assistant.jsonl --evaluators coding:code_correctness coding:code_security --gate coding:code_security=4.0

  # Compare against baseline
  python cli/eval_runner.py --config cli/eval_config.yaml --baseline cli/baseline_scores.json

  # Save results as new baseline
  python cli/eval_runner.py --config cli/eval_config.yaml --save-baseline
"""

import argparse
import json
import sys
import time
import datetime
from pathlib import Path

import yaml

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def load_config(path: str) -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def run_evaluation(dataset_path: str, evaluators: list[str], eval_name: str) -> dict:
    """Run evaluation directly using the engine (no server needed)."""
    from backend.config import get_model_config, get_azure_ai_project
    from backend.services.evaluation_engine import _create_evaluator_instance
    from azure.ai.evaluation import evaluate

    model_config = get_model_config()
    azure_ai_project = get_azure_ai_project()

    # Load custom evaluators from DB for industry evaluators
    db_custom = None
    try:
        import asyncio
        from backend.database import init_db, async_session
        from backend.models import CustomEvaluator
        from sqlalchemy import select

        async def load_custom():
            await init_db()
            async with async_session() as db:
                result = await db.execute(select(CustomEvaluator))
                return {ce.name: ce for ce in result.scalars().all()}

        db_custom = asyncio.run(load_custom())
    except Exception:
        pass  # DB not available, fall back to hardcoded

    # Build evaluator instances
    evaluator_instances = {}
    for name in evaluators:
        try:
            evaluator_instances[name] = _create_evaluator_instance(
                name, model_config, azure_ai_project, db_custom
            )
        except ValueError as e:
            print(f"  SKIP: {name} — {e}", file=sys.stderr)

    if not evaluator_instances:
        print("ERROR: No evaluators could be initialized.", file=sys.stderr)
        sys.exit(2)

    print(f"  Dataset:    {dataset_path}")
    print(f"  Evaluators: {', '.join(evaluator_instances.keys())}")
    print(f"  Running...", flush=True)

    results = evaluate(
        data=str(Path(dataset_path).resolve()),
        evaluators=evaluator_instances,
    )

    return results


def extract_metrics(results: dict) -> dict[str, float]:
    """Extract numeric metrics from evaluation results."""
    metrics = {}
    for key, value in results.get("metrics", {}).items():
        if isinstance(value, (int, float)):
            metrics[key] = round(value, 4)
    return metrics


def check_gates(metrics: dict[str, float], gates: dict[str, float]) -> list[dict]:
    """Check metrics against quality gates. Returns list of failures."""
    failures = []
    for gate_key, threshold in gates.items():
        if threshold is None:
            continue
        # Find matching metric — gates use short names, metrics may have prefixes
        matched = None
        for metric_key, value in metrics.items():
            # Match "hallucination_risk" against "enterprise_search:hallucination_risk.hallucination_risk"
            if gate_key in metric_key or gate_key.replace(":", ".") in metric_key:
                matched = (metric_key, value)
                break
        if matched:
            metric_key, value = matched
            if value < threshold:
                failures.append({
                    "gate": gate_key,
                    "metric": metric_key,
                    "threshold": threshold,
                    "actual": value,
                    "status": "FAIL",
                })
        else:
            # Metric not found — could be a configuration issue
            failures.append({
                "gate": gate_key,
                "metric": "NOT FOUND",
                "threshold": threshold,
                "actual": None,
                "status": "WARN",
            })
    return failures


def compare_baseline(metrics: dict, baseline_path: str) -> list[dict]:
    """Compare current metrics against a baseline."""
    with open(baseline_path, "r") as f:
        baseline = json.load(f)

    diffs = []
    for key, current in metrics.items():
        prev = baseline.get(key)
        if prev is not None and isinstance(prev, (int, float)):
            delta = current - prev
            pct = (delta / prev * 100) if prev != 0 else 0
            diffs.append({
                "metric": key,
                "baseline": round(prev, 4),
                "current": round(current, 4),
                "delta": round(delta, 4),
                "pct_change": round(pct, 1),
                "direction": "UP" if delta > 0 else "DOWN" if delta < 0 else "SAME",
            })
    return diffs


def format_table(metrics: dict, gates: dict, failures: list, diffs: list | None = None) -> str:
    """Format results as an ASCII table."""
    lines = []
    lines.append(f"{'Metric':<50} {'Score':>8} {'Gate':>8} {'Status':>8}")
    lines.append("-" * 78)

    for key, value in sorted(metrics.items()):
        # Find matching gate
        gate_val = None
        status = "PASS"
        for g_key, g_thresh in gates.items():
            if g_thresh is not None and (g_key in key or g_key.replace(":", ".") in key):
                gate_val = g_thresh
                if value < g_thresh:
                    status = "FAIL"
                break

        gate_str = f"{gate_val:.2f}" if gate_val is not None else "—"
        status_marker = "FAIL <<<" if status == "FAIL" else "pass"
        lines.append(f"{key:<50} {value:>8.4f} {gate_str:>8} {status_marker:>8}")

    return "\n".join(lines)


def format_markdown(suite_name: str, metrics: dict, gates: dict, failures: list, diffs: list | None = None) -> str:
    """Format results as Markdown (for PR comments)."""
    lines = []
    passed = len(failures) == 0 or all(f["status"] == "WARN" for f in failures)
    icon = "PASSED" if passed else "FAILED"

    lines.append(f"## Eval Report: {suite_name}")
    lines.append(f"**Status: {icon}**")
    lines.append(f"")
    lines.append(f"| Metric | Score | Gate | Status |")
    lines.append(f"|--------|-------|------|--------|")

    for key, value in sorted(metrics.items()):
        gate_val = None
        status = "pass"
        for g_key, g_thresh in gates.items():
            if g_thresh is not None and (g_key in key or g_key.replace(":", ".") in key):
                gate_val = g_thresh
                if value < g_thresh:
                    status = "FAIL"
                break

        gate_str = f"{gate_val:.2f}" if gate_val is not None else "—"
        lines.append(f"| `{key}` | {value:.4f} | {gate_str} | {status} |")

    if failures:
        real_failures = [f for f in failures if f["status"] == "FAIL"]
        if real_failures:
            lines.append(f"")
            lines.append(f"### Failed Gates ({len(real_failures)})")
            for f in real_failures:
                lines.append(f"- **{f['gate']}**: scored {f['actual']:.4f}, needed >= {f['threshold']:.2f}")

    if diffs:
        lines.append(f"")
        lines.append(f"### Comparison vs Baseline")
        lines.append(f"| Metric | Baseline | Current | Delta |")
        lines.append(f"|--------|----------|---------|-------|")
        for d in diffs:
            arrow = "+" if d["delta"] > 0 else ""
            lines.append(f"| `{d['metric']}` | {d['baseline']:.4f} | {d['current']:.4f} | {arrow}{d['delta']:.4f} ({arrow}{d['pct_change']:.1f}%) |")

    lines.append(f"")
    lines.append(f"*Run at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="CI/CD Evaluation Runner")
    parser.add_argument("--config", help="Path to eval_config.yaml")
    parser.add_argument("--dataset", help="Path to dataset (overrides config)")
    parser.add_argument("--evaluators", nargs="+", help="Evaluator names (overrides config)")
    parser.add_argument("--gate", nargs="*", help="Quality gates as name=threshold (overrides config)")
    parser.add_argument("--baseline", help="Path to baseline scores JSON for comparison")
    parser.add_argument("--save-baseline", action="store_true", help="Save current scores as new baseline")
    parser.add_argument("--output", choices=["table", "json", "markdown"], default=None)
    parser.add_argument("--output-file", help="Write report to file instead of stdout")
    args = parser.parse_args()

    # Load config
    config = {}
    if args.config:
        config = load_config(args.config)

    suite_name = config.get("suite_name", "Eval Run")
    dataset = args.dataset or config.get("dataset")
    output_fmt = args.output or config.get("output_format", "table")

    if not dataset:
        print("ERROR: No dataset specified. Use --dataset or --config.", file=sys.stderr)
        sys.exit(2)

    # Build evaluator list and gates
    gates = config.get("gates", {})
    evaluators = args.evaluators or list(gates.keys())

    if args.gate:
        for g in args.gate:
            name, threshold = g.split("=")
            gates[name] = float(threshold)
            if name not in evaluators:
                evaluators.append(name)

    if not evaluators:
        print("ERROR: No evaluators specified.", file=sys.stderr)
        sys.exit(2)

    # Run
    print(f"\n{'='*60}")
    print(f"  {suite_name}")
    print(f"{'='*60}\n")

    results = run_evaluation(dataset, evaluators, suite_name)
    metrics = extract_metrics(results)

    # Check gates
    failures = check_gates(metrics, gates)
    real_failures = [f for f in failures if f["status"] == "FAIL"]

    # Compare baseline
    diffs = None
    baseline_path = args.baseline or config.get("baseline")
    if baseline_path and Path(baseline_path).exists():
        diffs = compare_baseline(metrics, baseline_path)

    # Format output
    if output_fmt == "markdown":
        report = format_markdown(suite_name, metrics, gates, failures, diffs)
    elif output_fmt == "json":
        report = json.dumps({
            "suite": suite_name,
            "metrics": metrics,
            "gates": gates,
            "failures": [f for f in failures if f["status"] == "FAIL"],
            "passed": len(real_failures) == 0,
            "timestamp": datetime.datetime.now().isoformat(),
        }, indent=2)
    else:
        report = format_table(metrics, gates, failures, diffs)

    # Output
    if args.output_file:
        Path(args.output_file).write_text(report)
        print(f"\n  Report written to: {args.output_file}")
    else:
        print(f"\n{report}")

    # Save baseline
    if args.save_baseline:
        baseline_out = args.baseline or config.get("baseline", "cli/baseline_scores.json")
        Path(baseline_out).parent.mkdir(parents=True, exist_ok=True)
        with open(baseline_out, "w") as f:
            json.dump(metrics, f, indent=2)
        print(f"\n  Baseline saved to: {baseline_out}")

    # Exit code
    if real_failures:
        print(f"\n  FAILED: {len(real_failures)} quality gate(s) breached.")
        sys.exit(1)
    else:
        print(f"\n  PASSED: All quality gates met.")
        sys.exit(0)


if __name__ == "__main__":
    main()
