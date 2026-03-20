"""
Demo 3: Custom Evaluators
==========================
Demonstrates building custom evaluators:
  - Code-based evaluators (no API needed)
  - Prompt-based evaluator using LLM as judge (needs API key)
  - Combining custom + built-in evaluators in evaluate()

Usage:
    python scripts/demo3_custom_evaluators.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from azure.ai.evaluation import F1ScoreEvaluator, evaluate

from src.config import get_model_config, project_root
from src.custom_evaluators.answer_length import AnswerLengthEvaluator
from src.custom_evaluators.json_validity import JSONValidityEvaluator
from src.custom_evaluators.keyword_presence import KeywordPresenceEvaluator
from src.custom_evaluators.friendliness import FriendlinessEvaluator
from src.utils.result_display import display_batch_results, display_single_result


def section_a_code_based():
    """Demonstrate code-based custom evaluators (no API needed)."""
    print("\n" + "=" * 60)
    print("Section A: Code-Based Custom Evaluators")
    print("=" * 60)
    print("  These evaluators run locally with no API keys.\n")

    # --- AnswerLengthEvaluator ---
    print("  1. AnswerLengthEvaluator")
    length_eval = AnswerLengthEvaluator()
    result = length_eval(
        response="The capital of France is Paris, which is also the largest city in the country."
    )
    display_single_result(result, "AnswerLength")

    # With bounds
    length_eval_bounded = AnswerLengthEvaluator(min_length=20, max_length=200)
    result = length_eval_bounded(response="Short.")
    display_single_result(result, "AnswerLength (bounded, too short)")

    # --- KeywordPresenceEvaluator ---
    print("  2. KeywordPresenceEvaluator")
    keyword_eval = KeywordPresenceEvaluator(keywords=["capital", "Paris", "France"])
    result = keyword_eval(
        response="The capital of France is Paris."
    )
    display_single_result(result, "KeywordPresence (all found)")

    result = keyword_eval(
        response="It's a beautiful city in Europe."
    )
    display_single_result(result, "KeywordPresence (some missing)")

    # --- JSONValidityEvaluator ---
    print("  3. JSONValidityEvaluator")
    json_eval = JSONValidityEvaluator()

    result = json_eval(response='{"name": "Paris", "country": "France", "population": 2161000}')
    display_single_result(result, "JSONValidity (valid)")

    result = json_eval(response="The capital is Paris")
    display_single_result(result, "JSONValidity (invalid)")


def section_b_prompt_based(model_config: dict):
    """Demonstrate prompt-based custom evaluator (needs API key)."""
    print("\n" + "=" * 60)
    print("Section B: Prompt-Based Custom Evaluator (LLM Judge)")
    print("=" * 60)
    print("  FriendlinessEvaluator uses an LLM to rate response friendliness.\n")

    friendliness_eval = FriendlinessEvaluator(model_config=model_config)

    examples = [
        {
            "label": "Friendly response",
            "response": (
                "Great question! I'd be happy to help you understand photosynthesis. "
                "It's a fascinating process where plants use sunlight to create their "
                "own food. Think of it like a plant's kitchen! 🌱"
            ),
        },
        {
            "label": "Neutral response",
            "response": "Photosynthesis is the process by which plants convert sunlight into glucose.",
        },
        {
            "label": "Curt response",
            "response": "Look it up.",
        },
    ]

    for ex in examples:
        print(f"  [{ex['label']}]")
        print(f"    Response: {ex['response'][:80]}...")
        result = friendliness_eval(response=ex["response"])
        display_single_result(result, "Friendliness")


def section_c_combined_evaluation(model_config: dict):
    """Combine custom and built-in evaluators in evaluate()."""
    print("\n" + "=" * 60)
    print("Section C: Combined Evaluation (Custom + Built-in)")
    print("=" * 60)

    data_path = str(project_root() / "data" / "sample_qa.jsonl")

    print("\n  Running evaluate() with mixed evaluators...")
    results = evaluate(
        data=data_path,
        evaluators={
            "f1_score": F1ScoreEvaluator(),
            "answer_length": AnswerLengthEvaluator(),
            "keyword_check": KeywordPresenceEvaluator(
                keywords=["the", "is"]  # common words to show varied scores
            ),
            "friendliness": FriendlinessEvaluator(model_config=model_config),
        },
    )

    display_batch_results(results)


if __name__ == "__main__":
    print("Demo 3: Custom Evaluators")
    print("=" * 60)

    # Section A runs without any API key
    section_a_code_based()

    # Sections B and C need a model endpoint
    print("\n  Loading model config for prompt-based evaluators...")
    model_config = get_model_config()

    section_b_prompt_based(model_config)
    section_c_combined_evaluation(model_config)

    print("\nDone - Demo 3 complete!")
