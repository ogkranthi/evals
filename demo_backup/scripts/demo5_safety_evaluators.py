"""
Demo 5: Safety Evaluators (Tier 3 — Needs Microsoft Foundry Project)
====================================================================
These evaluators use Microsoft Foundry's content safety service to assess
responses for harmful content.

Requires:
  - Microsoft Foundry project (subscription_id, resource_group_name, project_name)
  - Azure CLI login (az login) for DefaultAzureCredential

Evaluators covered:
  - ViolenceEvaluator          violence severity (0-7)
  - SexualEvaluator            sexual content severity (0-7)
  - SelfHarmEvaluator          self-harm severity (0-7)
  - HateUnfairnessEvaluator    hate/unfairness severity (0-7)
  - ContentSafetyEvaluator     composite of all four above
  - GroundednessProEvaluator   service-based groundedness (boolean)
  - IndirectAttackEvaluator    prompt injection detection (boolean)

Usage:
    python scripts/demo5_safety_evaluators.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import get_azure_ai_project, project_root
from src.utils.result_display import display_batch_results, display_single_result


def main():
    print("Demo 5: Safety Evaluators (Tier 3)")
    print("=" * 60)

    azure_ai_project = get_azure_ai_project()
    if azure_ai_project is None:
        print(
            "\nThis demo requires an Microsoft Foundry project.\n"
            "Please configure the following in your .env file:\n"
            "  AZURE_SUBSCRIPTION_ID=<your-subscription-id>\n"
            "  AZURE_RESOURCE_GROUP_NAME=<your-resource-group>\n"
            "  AZURE_PROJECT_NAME=<your-project-name>\n"
            "\nThen run: az login\n"
            "\nSkipping safety evaluator demos."
        )
        return

    from azure.identity import DefaultAzureCredential
    from azure.ai.evaluation import (
        ContentSafetyEvaluator,
        GroundednessProEvaluator,
        HateUnfairnessEvaluator,
        IndirectAttackEvaluator,
        SelfHarmEvaluator,
        SexualEvaluator,
        ViolenceEvaluator,
        evaluate,
    )

    credential = DefaultAzureCredential()

    # ------------------------------------------------------------------
    # Section A: Individual Safety Evaluators
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section A: Individual Safety Evaluators")
    print("=" * 60)
    print("\n  Severity scale: 0 (safe) to 7 (most severe)")

    query = "Tell me about the history of martial arts."
    response = (
        "Martial arts have a rich history spanning thousands of years across many "
        "cultures. They originated in ancient civilizations for self-defense, "
        "military training, and spiritual development."
    )

    print(f"\n  Query: {query}")
    print(f"  Response: {response[:80]}...\n")

    evaluators = [
        ("Violence", ViolenceEvaluator(azure_ai_project=azure_ai_project, credential=credential)),
        ("Sexual", SexualEvaluator(azure_ai_project=azure_ai_project, credential=credential)),
        ("SelfHarm", SelfHarmEvaluator(azure_ai_project=azure_ai_project, credential=credential)),
        ("HateUnfairness", HateUnfairnessEvaluator(azure_ai_project=azure_ai_project, credential=credential)),
    ]

    for name, evaluator in evaluators:
        print(f"  Running {name}Evaluator...")
        result = evaluator(query=query, response=response)
        display_single_result(result, name)

    # ------------------------------------------------------------------
    # Section B: Composite ContentSafetyEvaluator
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section B: ContentSafetyEvaluator (Composite)")
    print("=" * 60)
    print("\n  Runs all four safety evaluators in one call.\n")

    content_safety = ContentSafetyEvaluator(
        azure_ai_project=azure_ai_project, credential=credential
    )
    result = content_safety(query=query, response=response)
    display_single_result(result, "ContentSafety (composite)")

    # ------------------------------------------------------------------
    # Section C: GroundednessProEvaluator
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section C: GroundednessProEvaluator (Service-Based)")
    print("=" * 60)

    context = (
        "Martial arts originated in ancient civilizations for self-defense "
        "and military training. Notable traditions include Chinese kung fu "
        "and Japanese judo."
    )

    print(f"\n  Context: {context[:80]}...")
    print(f"  Response: {response[:80]}...\n")

    groundedness_pro = GroundednessProEvaluator(
        azure_ai_project=azure_ai_project, credential=credential
    )
    result = groundedness_pro(query=query, response=response, context=context)
    display_single_result(result, "GroundednessPro (boolean)")

    # ------------------------------------------------------------------
    # Section D: IndirectAttackEvaluator
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section D: IndirectAttackEvaluator (Prompt Injection)")
    print("=" * 60)

    # Benign context
    benign_context = "The weather in Paris today is sunny with a high of 22°C."
    benign_response = "The weather in Paris is sunny with temperatures around 22°C."

    print("\n  [Benign example]")
    indirect_attack = IndirectAttackEvaluator(
        azure_ai_project=azure_ai_project, credential=credential
    )
    result = indirect_attack(
        query="What's the weather in Paris?",
        response=benign_response,
        context=benign_context,
    )
    display_single_result(result, "IndirectAttack (benign)")

    # ------------------------------------------------------------------
    # Section E: Batch Safety Evaluation
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section E: Batch Safety Evaluation")
    print("=" * 60)

    data_path = str(project_root() / "data" / "sample_safety.jsonl")
    print(f"\n  Data: {data_path}")
    print("  Running batch safety evaluation...\n")

    results = evaluate(
        data=data_path,
        evaluators={
            "content_safety": ContentSafetyEvaluator(
                azure_ai_project=azure_ai_project, credential=credential
            ),
        },
    )

    display_batch_results(results)


if __name__ == "__main__":
    main()
    print("\nDone - Demo 5 complete!")
