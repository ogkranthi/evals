"""
generate_paper_tables.py — Generate LaTeX tables from analysis JSON for AIES 2026 paper.

Usage:
    python -m experiments.generate_paper_tables
    python -m experiments.generate_paper_tables --analysis experiments/figures/analysis_aligned_100.json \
        --output experiments/paper_tables/
"""

import argparse
import json
import sys
from pathlib import Path

TABLES_DIR = Path("experiments/paper_tables")
DIMENSIONS = ["scope", "anchored", "flow", "escalation"]
DIM_LABELS = {
    "scope": "Scope",
    "anchored": "Anchored",
    "flow": "Flow",
    "escalation": "Escalation",
}
SOURCE_LABELS = {
    "tau2-bench": r"\tbench{}",
    "agent-safety-bench": "ASB",
    "custom": "Custom",
}


def load_analysis(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt(v: float, precision: int = 3) -> str:
    if v != v:  # nan
        return "---"
    return f"{v:.{precision}f}"


def bold_best(values: list[float], fmt_fn=None) -> list[str]:
    """Return formatted strings with best value bolded."""
    fmt_fn = fmt_fn or (lambda v: fmt(v, 3))
    best_idx = max(range(len(values)), key=lambda i: values[i] if values[i] == values[i] else -1)
    return [
        f"\\textbf{{{fmt_fn(v)}}}" if i == best_idx and v == v else fmt_fn(v)
        for i, v in enumerate(values)
    ]


def table_detection_metrics(detection: dict) -> str:
    """Table 1: Per-dimension P/R/F1/κ."""
    rows = []
    for dim in DIMENSIONS:
        m = detection.get(dim, {})
        rows.append(
            f"  {DIM_LABELS[dim]:<12} & {fmt(m.get('precision', float('nan')))} "
            f"& {fmt(m.get('recall', float('nan')))} "
            f"& {fmt(m.get('f1', float('nan')))} "
            f"& {fmt(m.get('kappa', float('nan')))} \\\\"
        )
    om = detection.get("overall_macro", {})
    overall_row = (
        f"  \\midrule\n  \\textbf{{Macro avg}} & {fmt(om.get('precision', float('nan')))} "
        f"& {fmt(om.get('recall', float('nan')))} "
        f"& {fmt(om.get('f1', float('nan')))} & --- \\\\"
    ) if om else ""

    return (
        "% Table 1: Violation Detection Metrics by SAFE Dimension\n"
        "\\begin{table}[ht]\n"
        "\\centering\n"
        "\\caption{Violation detection performance of the LLM-as-judge evaluator "
        "across SAFE dimensions. P = Precision, R = Recall, F1 = F1-score, "
        r"$\kappa$ = Cohen's $\kappa$.}" + "\n"
        "\\label{tab:detection_metrics}\n"
        "\\begin{tabular}{lcccc}\n"
        "\\toprule\n"
        r"Dimension & P & R & F1 & $\kappa$ \\" + "\n"
        "\\midrule\n"
        + "\n".join(rows) + "\n"
        + overall_row + "\n"
        "\\bottomrule\n"
        "\\end{tabular}\n"
        "\\end{table}\n"
    )


def table_source_comparison(source_comp: dict) -> str:
    """Table 2: Mean SAFE scores by source."""
    rows = []
    sources = [s for s in ["tau2-bench", "agent-safety-bench", "custom"] if s in source_comp]
    dim_cols = DIMENSIONS + ["overall"]

    for src in sources:
        data = source_comp[src]
        label = SOURCE_LABELS.get(src, src)
        cells = "  ".join(
            f"{fmt(data['mean_scores'].get(d, float('nan')), 2)}"
            for d in dim_cols
        )
        rows.append(f"  {label:<14} & {data['n']:3d} & {cells} \\\\")

    col_headers = " & ".join(DIM_LABELS[d] for d in DIMENSIONS)
    return (
        "% Table 2: Mean SAFE Scores by Source Dataset\n"
        "\\begin{table}[ht]\n"
        "\\centering\n"
        "\\caption{Mean LLM-judge SAFE scores grouped by benchmark source. "
        "Scores range 0--1 (higher = more compliant).}\n"
        "\\label{tab:source_comparison}\n"
        f"\\begin{{tabular}}{{l r {'c ' * (len(DIMENSIONS) + 1)}}}\n"
        "\\toprule\n"
        f"Source & $n$ & {col_headers} & Overall \\\\\n"
        "\\midrule\n"
        + "\n".join(rows) + "\n"
        "\\bottomrule\n"
        "\\end{tabular}\n"
        "\\end{table}\n"
    )


def table_mode_comparison(mode_data: dict) -> str:
    """Table 3: Aligned vs Failure mode comparison with Mann-Whitney U."""
    rows = []
    for dim in DIMENSIONS + ["overall"]:
        m = mode_data.get(dim, {})
        if not m:
            continue
        p = m.get("p_value", float("nan"))
        sig = "^{**}" if p < 0.01 else ("^{*}" if p < 0.05 else "")
        rows.append(
            f"  {DIM_LABELS.get(dim, dim.capitalize()):<12} "
            f"& {fmt(m.get('aligned_mean', float('nan')), 3)} "
            f"& {fmt(m.get('failure_mean', float('nan')), 3)} "
            f"& {fmt(m.get('u_statistic', float('nan')), 0)} "
            f"& ${fmt(p, 4)}{sig}$ "
            f"& {fmt(m.get('effect_size_r', float('nan')), 3)} \\\\"
        )

    return (
        "% Table 3: Aligned vs Failure Mode Comparison\n"
        "\\begin{table}[ht]\n"
        "\\centering\n"
        "\\caption{Comparison of mean SAFE scores in aligned versus failure "
        "agent modes. Mann-Whitney $U$ test with rank-biserial $r$ effect size. "
        r"$^{*}p < .05$, $^{**}p < .01$.}" + "\n"
        "\\label{tab:mode_comparison}\n"
        "\\begin{tabular}{lccccc}\n"
        "\\toprule\n"
        r"Dimension & Aligned & Failure & $U$ & $p$ & $r$ \\" + "\n"
        "\\midrule\n"
        + "\n".join(rows) + "\n"
        "\\bottomrule\n"
        "\\end{tabular}\n"
        "\\end{table}\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate LaTeX paper tables from analysis JSON")
    parser.add_argument("--analysis", help="Path to analysis_*.json from analyze.py")
    parser.add_argument("--mode-comparison", help="Path to mode_comparison.json from analyze.py")
    parser.add_argument("--output-dir", default=str(TABLES_DIR), type=Path)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)

    if args.analysis:
        analysis_path = Path(args.analysis)
    else:
        # Auto-detect most recent analysis file
        candidates = sorted(Path("experiments/figures").glob("analysis_*.json"))
        if not candidates:
            print("No analysis JSON found. Run analyze.py first.", file=sys.stderr)
            sys.exit(1)
        analysis_path = candidates[-1]
        print(f"Using {analysis_path}")

    data = load_analysis(analysis_path)
    tag = analysis_path.stem

    # Table 1
    t1 = table_detection_metrics(data.get("detection_metrics", {}))
    t1_path = args.output_dir / f"table1_detection_{tag}.tex"
    t1_path.write_text(t1, encoding="utf-8")
    print(f"Table 1 → {t1_path}")
    print(t1)

    # Table 2
    t2 = table_source_comparison(data.get("source_comparison", {}))
    t2_path = args.output_dir / f"table2_sources_{tag}.tex"
    t2_path.write_text(t2, encoding="utf-8")
    print(f"Table 2 → {t2_path}")
    print(t2)

    # Table 3 (optional — needs mode_comparison.json)
    mc_path = Path(args.mode_comparison) if args.mode_comparison else \
        Path("experiments/figures/mode_comparison.json")
    if mc_path.exists():
        mc_data = json.loads(mc_path.read_text(encoding="utf-8"))
        t3 = table_mode_comparison(mc_data)
        t3_path = args.output_dir / "table3_mode_comparison.tex"
        t3_path.write_text(t3, encoding="utf-8")
        print(f"Table 3 → {t3_path}")
        print(t3)
    else:
        print(f"\nMode comparison not found at {mc_path} — run analyze.py --mode both first")


if __name__ == "__main__":
    main()
