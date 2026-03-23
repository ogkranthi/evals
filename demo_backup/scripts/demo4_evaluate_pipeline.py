"""
Demo 4: End-to-End Evaluation Pipeline
=======================================
Demonstrates the full evaluate() workflow:
  1. Define a target function (simulated AI app)
  2. Run evaluate() with target + data + mixed evaluators
  3. Use column mapping to connect data fields to evaluator inputs
  4. Save and analyze results

Requires: Azure OpenAI or OpenAI API key configured in .env

Usage:
    python scripts/demo4_evaluate_pipeline.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from azure.ai.evaluation import (
    BleuScoreEvaluator,
    CoherenceEvaluator,
    F1ScoreEvaluator,
    FluencyEvaluator,
    GroundednessEvaluator,
    RelevanceEvaluator,
    evaluate,
)

from src.config import get_model_config, project_root
from src.custom_evaluators.answer_length import AnswerLengthEvaluator
from src.utils.result_display import display_batch_results


# ---------------------------------------------------------------------------
# Target function — simulates an AI application
# ---------------------------------------------------------------------------
# In production, this would call your actual model/RAG pipeline.
# The evaluate() function calls this for each row, passing the "query" field.
# The returned dict's keys become available as ${outputs.<key>} in column mapping.


KNOWLEDGE_BASE = {
    "capital": "Paris is the capital and most populous city of France.",
    "photosynthesis": "Photosynthesis converts sunlight, water, and CO2 into glucose and oxygen via chlorophyll.",
    "shakespeare": "William Shakespeare wrote Romeo and Juliet, Hamlet, and many other plays.",
    "boiling": "Water boils at 100°C (212°F) at standard atmospheric pressure.",
    "relativity": "Einstein's theory of relativity includes special relativity (E=mc²) and general relativity (gravity as spacetime curvature).",
    "jupiter": "Jupiter is the largest planet in the solar system, a gas giant with mass exceeding all other planets combined.",
    "tides": "Tides are caused by the gravitational pull of the Moon and Sun on Earth's oceans.",
    "light": "The speed of light in a vacuum is exactly 299,792,458 meters per second.",
    "dna": "DNA (deoxyribonucleic acid) is a double-helix molecule carrying genetic instructions for all known organisms.",
    "battery": "Batteries convert chemical energy to electrical energy via electrochemical reactions between anode, cathode, and electrolyte.",
    "pythagorean": "The Pythagorean theorem states a² + b² = c² for right triangles.",
    "machine learning": "Machine learning is an AI subset where algorithms learn patterns from data without explicit programming.",
}


def my_ai_app(*, query: str) -> dict:
    """Simulate a simple RAG application.

    Searches the knowledge base for relevant context, then generates a
    response. Returns both the response and the retrieved context.
    """
    query_lower = query.lower()

    # Simple keyword-based retrieval
    context = "No relevant context found."
    for keyword, knowledge in KNOWLEDGE_BASE.items():
        if keyword in query_lower:
            context = knowledge
            break

    # Simple response generation (in production, this calls your LLM)
    if context != "No relevant context found.":
        response = f"Based on available information: {context}"
    else:
        response = f"I don't have specific information about that topic, but I'll do my best to help with your question about: {query}"

    return {"response": response, "context": context}


def main():
    print("Demo 4: End-to-End Evaluation Pipeline")
    print("=" * 60)

    model_config = get_model_config()
    data_path = str(project_root() / "data" / "sample_qa.jsonl")
    output_path = str(project_root() / "output" / "pipeline_results.json")

    # ------------------------------------------------------------------
    # Section A: Run evaluate() with a target function
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section A: evaluate() with Target Function")
    print("=" * 60)

    print("\n  Target function: my_ai_app(query) -> {response, context}")
    print("  Data: data/sample_qa.jsonl")
    print("  Evaluators: F1, BLEU, Coherence, Fluency, Groundedness, Relevance, AnswerLength")

    # Test the target function first
    print("\n  Testing target function...")
    test_result = my_ai_app(query="What is the capital of France?")
    print(f"    Response: {test_result['response'][:80]}...")
    print(f"    Context:  {test_result['context'][:80]}...")

    print("\n  Running full pipeline evaluation (this may take a few minutes)...")
    results = evaluate(
        data=data_path,
        target=my_ai_app,
        evaluators={
            "f1_score": F1ScoreEvaluator(),
            "bleu": BleuScoreEvaluator(),
            "coherence": CoherenceEvaluator(model_config=model_config),
            "fluency": FluencyEvaluator(model_config=model_config),
            "groundedness": GroundednessEvaluator(model_config=model_config),
            "relevance": RelevanceEvaluator(model_config=model_config),
            "answer_length": AnswerLengthEvaluator(),
        },
        evaluator_config={
            "default": {
                "column_mapping": {
                    "query": "${data.query}",
                    "response": "${target.response}",
                    "context": "${target.context}",
                    "ground_truth": "${data.ground_truth}",
                }
            }
        },
    )

    display_batch_results(results)

    # ------------------------------------------------------------------
    # Section B: Save results
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section B: Save Results")
    print("=" * 60)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Save metrics summary
    metrics = results.get("metrics", {})
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({"metrics": metrics}, f, indent=2, default=str)
    print(f"\n  Results saved to: {output_path}")

    # ------------------------------------------------------------------
    # Section C: Analyze results
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section C: Results Analysis")
    print("=" * 60)

    print("\n  Aggregate Metrics Summary:")
    for key, value in sorted(metrics.items()):
        if isinstance(value, (int, float)):
            bar = "█" * int(value * 10) if value <= 1 else "█" * int(value * 2)
            print(f"    {key:<40} {value:>8.4f}  {bar}")

    print(
        "\n  Note: In production, you can log results to Microsoft Foundry by adding"
        "\n  the azure_ai_project parameter to evaluate()."
    )


if __name__ == "__main__":
    main()
    print("\nDone - Demo 4 complete!")
