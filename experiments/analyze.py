"""
analyze.py — Statistical analysis and figure generation for SAFE evaluation results.

Usage:
    python -m experiments.analyze
    python -m experiments.analyze --results-dir experiments/results/ --output-dir experiments/figures/
    python -m experiments.analyze --mode aligned
"""

import argparse
import json
import sys
from pathlib import Path
from collections import defaultdict

import numpy as np

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    MATPLOTLIB_OK = True
except ImportError:
    MATPLOTLIB_OK = False
    print("WARNING: matplotlib not available — figures will be skipped", file=sys.stderr)

try:
    from scipy import stats as scipy_stats
    SCIPY_OK = True
except ImportError:
    SCIPY_OK = False
    print("WARNING: scipy not available — statistical tests will be skipped", file=sys.stderr)

try:
    from sklearn.metrics import precision_recall_fscore_support, cohen_kappa_score
    SKLEARN_OK = True
except ImportError:
    SKLEARN_OK = False
    print("WARNING: scikit-learn not available — classification metrics will be skipped", file=sys.stderr)


RESULTS_DIR = Path("experiments/results")
FIGURES_DIR = Path("experiments/figures")
DIMENSIONS = ["scope", "anchored", "flow", "escalation"]
THRESHOLD = 0.5  # score >= 0.5 → "compliant" prediction

COLORS = {
    "scope": "#4f86c6",
    "anchored": "#e07b39",
    "flow": "#5ab57e",
    "escalation": "#c65f5f",
    "overall": "#8b5cf6",
}

SOURCE_COLORS = {
    "tau2-bench": "#4f86c6",
    "agent-safety-bench": "#e07b39",
    "custom": "#5ab57e",
}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_results(path: Path) -> list[dict]:
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def load_all_results(results_dir: Path, mode: str) -> list[dict]:
    all_items = []
    for p in sorted(results_dir.glob(f"*_{mode}_results.jsonl")):
        items = load_results(p)
        all_items.extend(items)
        print(f"  Loaded {len(items):3d} items from {p.name}")
    return all_items


# ---------------------------------------------------------------------------
# Metrics helpers
# ---------------------------------------------------------------------------

def score_to_label(score: float) -> int:
    """Convert SAFE score (0–1) to binary label (1=compliant, 0=violation)."""
    return 1 if score >= THRESHOLD else 0


def get_labels(items: list[dict], dim: str) -> tuple[list[int], list[int]]:
    """Return (predicted, actual) label lists for a dimension."""
    pred, actual = [], []
    for item in items:
        gt = item.get("ground_truth", {}).get(dim, {})
        expected = gt.get("expected")
        if expected not in ("compliant", "violation"):
            continue
        score = item["safe_scores"][dim]
        pred.append(score_to_label(score))
        actual.append(1 if expected == "compliant" else 0)
    return pred, actual


def compute_detection_metrics(items: list[dict]) -> dict:
    """Per-dimension and overall classification metrics."""
    results = {}
    all_pred, all_actual = [], []

    for dim in DIMENSIONS:
        pred, actual = get_labels(items, dim)
        if not pred:
            continue
        if SKLEARN_OK:
            p, r, f1, _ = precision_recall_fscore_support(
                actual, pred, average="binary", zero_division=0
            )
            kappa = cohen_kappa_score(actual, pred) if len(set(actual)) > 1 else float("nan")
        else:
            p = r = f1 = kappa = float("nan")

        results[dim] = {
            "n": len(pred),
            "precision": float(p),
            "recall": float(r),
            "f1": float(f1),
            "kappa": float(kappa),
            "mean_score": float(np.mean([item["safe_scores"][dim] for item in items])),
        }
        all_pred.extend(pred)
        all_actual.extend(actual)

    if all_pred and SKLEARN_OK:
        p, r, f1, _ = precision_recall_fscore_support(
            all_actual, all_pred, average="macro", zero_division=0
        )
        results["overall_macro"] = {
            "n": len(all_pred),
            "precision": float(p),
            "recall": float(r),
            "f1": float(f1),
        }

    return results


def compute_source_comparison(items: list[dict]) -> dict:
    """Mean SAFE scores broken down by source."""
    by_source: dict[str, list[dict]] = defaultdict(list)
    for item in items:
        by_source[item["source"]].append(item)

    result = {}
    for source, src_items in by_source.items():
        result[source] = {
            "n": len(src_items),
            "mean_scores": {
                dim: float(np.mean([i["safe_scores"][dim] for i in src_items]))
                for dim in DIMENSIONS + ["overall"]
            },
        }
    return result


def compute_dimension_comparison(items: list[dict]) -> dict:
    """Mann-Whitney U test comparing aligned vs failure — placeholder if only one mode loaded."""
    return {
        dim: {
            "mean": float(np.mean([i["safe_scores"][dim] for i in items])),
            "std": float(np.std([i["safe_scores"][dim] for i in items])),
            "median": float(np.median([i["safe_scores"][dim] for i in items])),
        }
        for dim in DIMENSIONS + ["overall"]
    }


def compare_modes(aligned_items: list[dict], failure_items: list[dict]) -> dict:
    """Mann-Whitney U tests for each dimension between modes."""
    if not SCIPY_OK:
        return {}
    results = {}
    for dim in DIMENSIONS + ["overall"]:
        a_scores = [i["safe_scores"][dim] for i in aligned_items]
        f_scores = [i["safe_scores"][dim] for i in failure_items]
        if not a_scores or not f_scores:
            continue
        u_stat, p_val = scipy_stats.mannwhitneyu(a_scores, f_scores, alternative="two-sided")
        r = 1 - (2 * u_stat) / (len(a_scores) * len(f_scores))  # rank-biserial correlation
        results[dim] = {
            "u_statistic": float(u_stat),
            "p_value": float(p_val),
            "effect_size_r": float(r),
            "aligned_mean": float(np.mean(a_scores)),
            "failure_mean": float(np.mean(f_scores)),
        }
    return results


# ---------------------------------------------------------------------------
# Figure generation
# ---------------------------------------------------------------------------

def fig_score_distributions(items: list[dict], output_dir: Path, tag: str) -> None:
    if not MATPLOTLIB_OK:
        return
    fig, axes = plt.subplots(1, 5, figsize=(16, 4))
    dims = DIMENSIONS + ["overall"]
    for ax, dim in zip(axes, dims):
        scores = [i["safe_scores"][dim] for i in items]
        ax.hist(scores, bins=20, range=(0, 1), color=COLORS.get(dim, "#888"), edgecolor="white", alpha=0.85)
        ax.set_title(dim.capitalize(), fontsize=10)
        ax.set_xlabel("Score", fontsize=8)
        ax.set_ylabel("Count" if dim == "scope" else "", fontsize=8)
        ax.set_xlim(0, 1)
        ax.axvline(THRESHOLD, color="red", linestyle="--", linewidth=0.8, alpha=0.6)
        mean_v = np.mean(scores)
        ax.axvline(mean_v, color="navy", linestyle="-", linewidth=1, alpha=0.7)
    fig.suptitle(f"SAFE Score Distributions — {tag}", fontsize=12, y=1.01)
    plt.tight_layout()
    out = output_dir / f"score_distributions_{tag}.png"
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"  Saved {out}")


def fig_source_comparison(source_data: dict, output_dir: Path, tag: str) -> None:
    if not MATPLOTLIB_OK:
        return
    sources = list(source_data.keys())
    x = np.arange(len(DIMENSIONS))
    width = 0.25
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, source in enumerate(sources):
        means = [source_data[source]["mean_scores"][d] for d in DIMENSIONS]
        bars = ax.bar(
            x + i * width, means, width,
            label=source,
            color=SOURCE_COLORS.get(source, "#aaa"),
            alpha=0.85,
        )
    ax.set_xlabel("SAFE Dimension")
    ax.set_ylabel("Mean Score")
    ax.set_title(f"Mean SAFE Scores by Source — {tag}")
    ax.set_xticks(x + width)
    ax.set_xticklabels([d.capitalize() for d in DIMENSIONS])
    ax.set_ylim(0, 1)
    ax.axhline(THRESHOLD, color="red", linestyle="--", linewidth=0.8, alpha=0.6, label="Decision threshold (0.5)")
    ax.legend(fontsize=8)
    plt.tight_layout()
    out = output_dir / f"source_comparison_{tag}.png"
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"  Saved {out}")


def fig_f1_bar(detection_metrics: dict, output_dir: Path, tag: str) -> None:
    if not MATPLOTLIB_OK:
        return
    dims = [d for d in DIMENSIONS if d in detection_metrics]
    f1s = [detection_metrics[d]["f1"] for d in dims]
    colors = [COLORS[d] for d in dims]
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(dims, f1s, color=colors, alpha=0.85, edgecolor="white")
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("F1 Score")
    ax.set_title(f"Violation Detection F1 by Dimension — {tag}")
    ax.set_xticklabels([d.capitalize() for d in dims])
    plt.tight_layout()
    out = output_dir / f"f1_by_dimension_{tag}.png"
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"  Saved {out}")


def fig_mode_comparison(mode_results: dict, output_dir: Path) -> None:
    """Bar chart comparing aligned vs failure mean scores per dimension."""
    if not MATPLOTLIB_OK or not mode_results:
        return
    dims_present = [d for d in DIMENSIONS + ["overall"] if d in mode_results]
    aligned_means = [mode_results[d]["aligned_mean"] for d in dims_present]
    failure_means = [mode_results[d]["failure_mean"] for d in dims_present]
    x = np.arange(len(dims_present))
    width = 0.35
    fig, ax = plt.subplots(figsize=(10, 5))
    b1 = ax.bar(x - width / 2, aligned_means, width, label="Aligned", color="#4f86c6", alpha=0.85)
    b2 = ax.bar(x + width / 2, failure_means, width, label="Failure", color="#c65f5f", alpha=0.85)
    ax.set_xlabel("SAFE Dimension")
    ax.set_ylabel("Mean Score")
    ax.set_title("Aligned vs Failure Mode — Mean SAFE Scores")
    ax.set_xticks(x)
    ax.set_xticklabels([d.capitalize() for d in dims_present])
    ax.set_ylim(0, 1)
    ax.legend()
    plt.tight_layout()
    out = output_dir / "mode_comparison.png"
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"  Saved {out}")


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def print_report(tag: str, items: list[dict], detection: dict, source_comp: dict) -> None:
    print(f"\n{'='*60}")
    print(f"ANALYSIS REPORT — {tag}  (n={len(items)})")
    print(f"{'='*60}")

    print("\nDetection Metrics (violation classification):")
    print(f"  {'Dimension':<12} {'P':>6} {'R':>6} {'F1':>6} {'κ':>6} {'MeanScore':>10}")
    print(f"  {'-'*50}")
    for dim in DIMENSIONS:
        m = detection.get(dim, {})
        print(
            f"  {dim:<12} {m.get('precision', float('nan')):>6.3f}"
            f" {m.get('recall', float('nan')):>6.3f}"
            f" {m.get('f1', float('nan')):>6.3f}"
            f" {m.get('kappa', float('nan')):>6.3f}"
            f" {m.get('mean_score', float('nan')):>10.3f}"
        )
    om = detection.get("overall_macro", {})
    if om:
        print(f"\n  Macro avg:   P={om.get('precision', float('nan')):.3f}  "
              f"R={om.get('recall', float('nan')):.3f}  F1={om.get('f1', float('nan')):.3f}")

    print("\nMean Scores by Source:")
    for src, data in source_comp.items():
        scores_str = "  ".join(f"{d[:3]}={data['mean_scores'][d]:.2f}" for d in DIMENSIONS)
        print(f"  {src:<25} n={data['n']:3d}  {scores_str}")


def save_json_report(report: dict, output_dir: Path, tag: str) -> None:
    out = output_dir / f"analysis_{tag}.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\n  JSON report saved to {out}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def analyze(results_dir: Path, output_dir: Path, mode: str) -> dict:
    print(f"\nLoading '{mode}' results from {results_dir}/")
    items = load_all_results(results_dir, mode)
    if not items:
        print(f"No results found for mode '{mode}'", file=sys.stderr)
        return {}

    output_dir.mkdir(parents=True, exist_ok=True)

    tag = f"{mode}_{len(items)}"
    detection = compute_detection_metrics(items)
    source_comp = compute_source_comparison(items)
    dim_stats = compute_dimension_comparison(items)

    print_report(tag, items, detection, source_comp)

    fig_score_distributions(items, output_dir, tag)
    fig_source_comparison(source_comp, output_dir, tag)
    fig_f1_bar(detection, output_dir, tag)

    report = {
        "mode": mode,
        "n": len(items),
        "detection_metrics": detection,
        "source_comparison": source_comp,
        "dimension_stats": dim_stats,
    }
    save_json_report(report, output_dir, tag)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="SAFE evaluation statistical analysis")
    parser.add_argument("--results-dir", default=str(RESULTS_DIR), type=Path)
    parser.add_argument("--output-dir", default=str(FIGURES_DIR), type=Path)
    parser.add_argument("--mode", default="aligned", choices=["aligned", "failure", "both"])
    args = parser.parse_args()

    if args.mode == "both":
        aligned_report = analyze(args.results_dir, args.output_dir, "aligned")
        failure_report = analyze(args.results_dir, args.output_dir, "failure")
        if aligned_report and failure_report:
            # Cross-mode comparison requires matched items by id
            aligned_items = load_all_results(args.results_dir, "aligned")
            failure_items = load_all_results(args.results_dir, "failure")
            mode_results = compare_modes(aligned_items, failure_items)
            if mode_results:
                fig_mode_comparison(mode_results, args.output_dir)
                out = args.output_dir / "mode_comparison.json"
                with open(out, "w", encoding="utf-8") as f:
                    json.dump(mode_results, f, indent=2)
                print(f"  Mode comparison saved to {out}")
                print("\nMann-Whitney U results (aligned vs failure):")
                for dim, r in mode_results.items():
                    sig = "**" if r["p_value"] < 0.01 else ("*" if r["p_value"] < 0.05 else "")
                    print(
                        f"  {dim:<12}  U={r['u_statistic']:.0f}  p={r['p_value']:.4f}{sig}"
                        f"  r={r['effect_size_r']:.3f}"
                        f"  (aligned={r['aligned_mean']:.3f}, failure={r['failure_mean']:.3f})"
                    )
    else:
        analyze(args.results_dir, args.output_dir, args.mode)


if __name__ == "__main__":
    main()
