"""
Demo 2: AI-Assisted Evaluators (Tier 2 — Needs Model Endpoint)
===============================================================
These evaluators use an LLM as a judge to assess quality dimensions
that can't be measured with simple string overlap.

Requires: Azure OpenAI or OpenAI API key configured in .env

Evaluators covered:
  - CoherenceEvaluator        logical consistency (1-5)
  - FluencyEvaluator          grammatical quality (1-5)
  - RelevanceEvaluator        query-response alignment (1-5)
  - GroundednessEvaluator     factual grounding in context (1-5)
  - SimilarityEvaluator       semantic similarity to ground truth (1-5)
  - RetrievalEvaluator        RAG retrieval quality (1-5)
  - QAEvaluator               composite of multiple quality metrics

Usage:
    python scripts/demo2_ai_assisted_evaluators.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from azure.ai.evaluation import (
    CoherenceEvaluator,
    FluencyEvaluator,
    GroundednessEvaluator,
    QAEvaluator,
    RelevanceEvaluator,
    RetrievalEvaluator,
    SimilarityEvaluator,
    evaluate,
)

from src.config import get_model_config, project_root
from src.utils.data_helpers import load_jsonl, print_data_summary
from src.utils.result_display import display_batch_results, display_single_result


def section_a_single_row(model_config: dict):
    """Run each AI-assisted evaluator on a single example."""
    print("\n" + "=" * 60)
    print("Section A: Single-Row AI-Assisted Evaluation")
    print("=" * 60)

    query = "What causes tides?"
    response = (
        "Tides are caused primarily by the gravitational pull of the Moon on "
        "Earth's oceans. The Sun also contributes to tidal forces, though to a "
        "lesser extent. The Moon's gravity creates tidal bulges on opposite sides "
        "of Earth, resulting in the regular rise and fall of sea levels."
    )
    context = (
        "Tides are caused primarily by the gravitational pull of the Moon and, "
        "to a lesser extent, the Sun on Earth's oceans. The Moon's gravity creates "
        "a bulge of water on the side of Earth closest to the Moon and another on "
        "the opposite side."
    )
    ground_truth = (
        "Tides are primarily caused by the gravitational pull of the Moon on "
        "Earth's oceans, with the Sun also contributing."
    )

    print(f"\n  Query: {query}")
    print(f"  Response: {response[:80]}...")
    print()

    # Coherence — logical consistency
    print("  Running CoherenceEvaluator...")
    coherence = CoherenceEvaluator(model_config=model_config)
    result = coherence(query=query, response=response)
    display_single_result(result, "Coherence (1-5)")

    # Fluency — grammatical quality
    print("  Running FluencyEvaluator...")
    fluency = FluencyEvaluator(model_config=model_config)
    result = fluency(query=query, response=response)
    display_single_result(result, "Fluency (1-5)")

    # Relevance — query-response alignment
    print("  Running RelevanceEvaluator...")
    relevance = RelevanceEvaluator(model_config=model_config)
    result = relevance(query=query, response=response)
    display_single_result(result, "Relevance (1-5)")

    # Groundedness — factual grounding in context
    print("  Running GroundednessEvaluator...")
    groundedness = GroundednessEvaluator(model_config=model_config)
    result = groundedness(query=query, response=response, context=context)
    display_single_result(result, "Groundedness (1-5)")

    # Similarity — semantic similarity to ground truth
    print("  Running SimilarityEvaluator...")
    similarity = SimilarityEvaluator(model_config=model_config)
    result = similarity(query=query, response=response, ground_truth=ground_truth)
    display_single_result(result, "Similarity (1-5)")


def section_b_conversation_mode(model_config: dict):
    """Evaluate a multi-turn conversation."""
    print("\n" + "=" * 60)
    print("Section B: Conversation-Mode Evaluation")
    print("=" * 60)

    conversation = {
        "messages": [
            {"role": "user", "content": "What is an API?"},
            {
                "role": "assistant",
                "content": (
                    "An API, or Application Programming Interface, is a set of rules "
                    "that allows different software applications to communicate with each "
                    "other. Think of it like a waiter taking your order to the kitchen."
                ),
                "context": (
                    "An API (Application Programming Interface) is a set of definitions "
                    "and protocols for building and integrating application software."
                ),
            },
            {"role": "user", "content": "Can you give me an example?"},
            {
                "role": "assistant",
                "content": (
                    "Sure! When you check the weather on your phone, the weather app "
                    "uses an API to request data from a weather service. The API defines "
                    "how to ask for data (the request) and what the response looks like."
                ),
                "context": (
                    "Common API examples include weather APIs, social media APIs, and "
                    "payment processing APIs like Stripe."
                ),
            },
        ]
    }

    print("\n  Evaluating a 2-turn conversation about APIs...")
    print(f"  Turns: {len([m for m in conversation['messages'] if m['role'] == 'user'])}")

    groundedness = GroundednessEvaluator(model_config=model_config)
    result = groundedness(conversation=conversation)
    display_single_result(result, "Groundedness (conversation)")

    coherence = CoherenceEvaluator(model_config=model_config)
    result = coherence(conversation=conversation)
    display_single_result(result, "Coherence (conversation)")


def section_c_qa_composite(model_config: dict):
    """Use the composite QAEvaluator for a single call with all quality metrics."""
    print("\n" + "=" * 60)
    print("Section C: QAEvaluator (Composite)")
    print("=" * 60)

    print("\n  QAEvaluator runs multiple quality evaluators in one call.")

    qa = QAEvaluator(model_config=model_config)
    result = qa(
        query="What is the Pythagorean theorem?",
        response=(
            "The Pythagorean theorem states that in a right-angled triangle, "
            "the square of the hypotenuse equals the sum of the squares of "
            "the other two sides: a² + b² = c²."
        ),
        context=(
            "In mathematics, the Pythagorean theorem states that in a right "
            "triangle, the area of the square on the hypotenuse is equal to "
            "the sum of the areas of the squares on the other two sides."
        ),
        ground_truth=(
            "The Pythagorean theorem: in a right triangle, a² + b² = c² "
            "where c is the hypotenuse."
        ),
    )
    display_single_result(result, "QAEvaluator (all metrics)")


def section_d_batch_evaluation(model_config: dict):
    """Batch evaluate the full dataset with AI-assisted evaluators."""
    print("\n" + "=" * 60)
    print("Section D: Batch Evaluation with AI-Assisted Evaluators")
    print("=" * 60)

    data_path = str(project_root() / "data" / "sample_qa.jsonl")
    data = load_jsonl(data_path)
    print("\n  Dataset:")
    print_data_summary(data)

    print("\n  Running batch evaluation (this may take a minute)...")
    results = evaluate(
        data=data_path,
        evaluators={
            "coherence": CoherenceEvaluator(model_config=model_config),
            "fluency": FluencyEvaluator(model_config=model_config),
            "relevance": RelevanceEvaluator(model_config=model_config),
            "groundedness": GroundednessEvaluator(model_config=model_config),
        },
    )

    display_batch_results(results)


if __name__ == "__main__":
    print("Demo 2: AI-Assisted Evaluators (Tier 2)")
    print("=" * 60)
    print("These evaluators use an LLM as a judge. Requires API key in .env")

    model_config = get_model_config()

    section_a_single_row(model_config)
    section_b_conversation_mode(model_config)
    section_c_qa_composite(model_config)
    section_d_batch_evaluation(model_config)

    print("\nDone - Demo 2 complete!")
