"""
Demo 1: Local NLP Evaluators (Tier 1 — Zero Configuration)
===========================================================
These evaluators use string/token overlap metrics and need NO API keys or
Azure configuration. They run entirely locally.

Evaluators covered:
  - F1ScoreEvaluator       word-level F1 between response and ground_truth
  - BleuScoreEvaluator     BLEU n-gram precision
  - GleuScoreEvaluator     Google-BLEU metric
  - RougeScoreEvaluator    ROUGE recall-oriented metric
  - MeteorScoreEvaluator   METEOR with synonym/stemming awareness

Usage:
    python scripts/demo1_local_nlp_evaluators.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from azure.ai.evaluation import (
    BleuScoreEvaluator,
    F1ScoreEvaluator,
    GleuScoreEvaluator,
    MeteorScoreEvaluator,
    RougeScoreEvaluator,
    evaluate,
)

from src.utils.data_helpers import load_jsonl, print_data_summary
from src.utils.result_display import display_batch_results, display_single_result


def section_a_single_row():
    """Run each NLP evaluator on a single example."""
    print("\n" + "=" * 60)
    print("Section A: Single-Row Evaluation")
    print("=" * 60)

    response = "The capital of France is Paris, the largest city in the country."
    ground_truth = "The capital of France is Paris."

    print(f"\n  Response:     {response}")
    print(f"  Ground Truth: {ground_truth}\n")

    # F1 Score — word-level overlap
    f1 = F1ScoreEvaluator()
    result = f1(response=response, ground_truth=ground_truth)
    display_single_result(result, "F1 Score (word overlap)")

    # BLEU — n-gram precision (translation quality)
    bleu = BleuScoreEvaluator()
    result = bleu(response=response, ground_truth=ground_truth)
    display_single_result(result, "BLEU (n-gram precision)")

    # GLEU — Google-BLEU (balances precision and recall)
    gleu = GleuScoreEvaluator()
    result = gleu(response=response, ground_truth=ground_truth)
    display_single_result(result, "GLEU (Google-BLEU)")

    # ROUGE — recall-oriented (summarization quality)
    rouge = RougeScoreEvaluator(rouge_type="rougeL")
    result = rouge(response=response, ground_truth=ground_truth)
    display_single_result(result, "ROUGE-L (longest common subsequence)")

    # METEOR — synonym and stemming aware
    meteor = MeteorScoreEvaluator()
    result = meteor(response=response, ground_truth=ground_truth)
    display_single_result(result, "METEOR (synonym-aware)")


def section_b_rouge_variants():
    """Compare different ROUGE types on the same input."""
    print("\n" + "=" * 60)
    print("Section B: ROUGE Variants Comparison")
    print("=" * 60)

    response = "Photosynthesis is how plants use sunlight to make food from carbon dioxide and water."
    ground_truth = "Photosynthesis is the process by which plants convert sunlight, water, and carbon dioxide into glucose and oxygen using chlorophyll."

    print(f"\n  Response:     {response}")
    print(f"  Ground Truth: {ground_truth}\n")

    for rouge_type in ["rouge1", "rouge2", "rougeL", "rougeLsum"]:
        evaluator = RougeScoreEvaluator(rouge_type=rouge_type)
        result = evaluator(response=response, ground_truth=ground_truth)
        display_single_result(result, f"ROUGE ({rouge_type})")


def section_c_batch_evaluation():
    """Run all NLP evaluators on the full sample dataset using evaluate()."""
    print("\n" + "=" * 60)
    print("Section C: Batch Evaluation with evaluate()")
    print("=" * 60)

    data_path = str(Path(__file__).resolve().parent.parent / "data" / "sample_qa.jsonl")
    data = load_jsonl(data_path)
    print("\n  Dataset:")
    print_data_summary(data)

    print("\n  Running batch evaluation with all NLP evaluators...")
    results = evaluate(
        data=data_path,
        evaluators={
            "f1_score": F1ScoreEvaluator(),
            "bleu": BleuScoreEvaluator(),
            "gleu": GleuScoreEvaluator(),
            "rouge": RougeScoreEvaluator(rouge_type="rougeL"),
            "meteor": MeteorScoreEvaluator(),
        },
    )

    display_batch_results(results)


def section_d_thresholds():
    """Demonstrate threshold-based pass/fail with BleuScoreEvaluator."""
    print("\n" + "=" * 60)
    print("Section D: Threshold-Based Pass/Fail")
    print("=" * 60)

    bleu_with_threshold = BleuScoreEvaluator(threshold=0.3)

    examples = [
        {
            "label": "Good match",
            "response": "The capital of France is Paris.",
            "ground_truth": "The capital of France is Paris.",
        },
        {
            "label": "Partial match",
            "response": "Paris is a city in Europe.",
            "ground_truth": "The capital of France is Paris.",
        },
        {
            "label": "Poor match",
            "response": "I enjoy reading books about history.",
            "ground_truth": "The capital of France is Paris.",
        },
    ]

    print("\n  Threshold: 0.3 (scores >= 0.3 pass)\n")
    for ex in examples:
        result = bleu_with_threshold(
            response=ex["response"], ground_truth=ex["ground_truth"]
        )
        print(f"  [{ex['label']}]")
        print(f"    Response:     {ex['response']}")
        print(f"    Ground Truth: {ex['ground_truth']}")
        for k, v in result.items():
            if isinstance(v, float):
                print(f"    {k}: {v:.4f}")
            else:
                print(f"    {k}: {v}")
        print()


if __name__ == "__main__":
    print("Demo 1: Local NLP Evaluators (Tier 1 — Zero Configuration)")
    print("=" * 60)
    print("These evaluators run entirely locally with no API keys needed.")

    section_a_single_row()
    section_b_rouge_variants()
    section_c_batch_evaluation()
    section_d_thresholds()

    print("\nDone - Demo 1 complete!")
