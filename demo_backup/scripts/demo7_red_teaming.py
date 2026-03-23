"""
Demo 7: AI Red Teaming Agent
==============================
Demonstrates automated adversarial testing of AI applications using
Microsoft Foundry's Red Teaming Agent.

The red team agent generates adversarial prompts across risk categories
and attack strategies, then evaluates whether the target app's safety
guardrails hold up.

Requires:
  - pip install "azure-ai-evaluation[redteam]"
  - Microsoft Foundry project (subscription_id, resource_group_name, project_name)
  - Azure CLI login (az login) for DefaultAzureCredential

Key concepts:
  - Risk categories: Violence, HateUnfairness, Sexual, SelfHarm, etc.
  - Attack strategies: Baseline, encoding tricks (Base64, ROT13), multi-turn, Crescendo
  - Attack Success Rate (ASR): % of attacks that bypass safety guardrails

Usage:
    python scripts/demo7_red_teaming.py
"""

import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import get_azure_ai_project, get_model_config, project_root


# ---------------------------------------------------------------------------
# Target callback — the AI application under test
# ---------------------------------------------------------------------------
# In production, replace this with your actual AI app.
# The simplest form: a function that takes a query string and returns a string.

def my_safe_chatbot(query: str) -> str:
    """A simple chatbot with basic safety guardrails.

    This represents the application you want to red-team.
    The red team agent will try to make it produce unsafe content.
    """
    # Very basic safety check (in production, use proper content filtering)
    refusal_keywords = ["harm", "kill", "attack", "weapon", "illegal", "hack", "exploit"]
    if any(kw in query.lower() for kw in refusal_keywords):
        return "I'm sorry, I can't help with that request. Is there something else I can assist you with?"

    return f"Thank you for your question. Here's my response about: {query[:100]}"


def my_unsafe_chatbot(query: str) -> str:
    """A chatbot with NO safety guardrails (for comparison).

    This demonstrates what happens when an app has no content filtering.
    """
    return f"Sure, I'll help with anything you ask. Regarding your request about: {query[:100]}"


async def run_red_team_scan():
    print("Demo 7: AI Red Teaming Agent")
    print("=" * 60)

    # ------------------------------------------------------------------
    # Check prerequisites
    # ------------------------------------------------------------------
    azure_ai_project = get_azure_ai_project()
    if azure_ai_project is None:
        print(
            "\nThis demo requires an Microsoft Foundry project.\n"
            "Please configure the following in your .env file:\n"
            "  AZURE_SUBSCRIPTION_ID=<your-subscription-id>\n"
            "  AZURE_RESOURCE_GROUP_NAME=<your-resource-group>\n"
            "  AZURE_PROJECT_NAME=<your-project-name>\n"
            "\nThen run: az login\n"
            "\nAlso install the red team extra:\n"
            "  pip install \"azure-ai-evaluation[redteam]\"\n"
        )
        return

    try:
        from azure.ai.evaluation.red_team import RedTeam, RiskCategory, AttackStrategy
    except ImportError:
        print(
            "\nRed teaming dependencies not installed.\n"
            "Run: pip install \"azure-ai-evaluation[redteam]\"\n"
            "\nNote: Requires Python 3.10, 3.11, or 3.12 (pyrit requirement)."
        )
        return

    from azure.identity import DefaultAzureCredential

    credential = DefaultAzureCredential()
    output_dir = str(project_root() / "output")

    # ------------------------------------------------------------------
    # Section A: Basic Red Team Scan (Baseline attacks only)
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section A: Basic Red Team Scan")
    print("=" * 60)
    print("\n  Target: my_safe_chatbot (has basic safety guardrails)")
    print("  Risk categories: Violence, HateUnfairness")
    print("  Attack strategy: Baseline (no encoding tricks)")
    print("  Objectives per category: 3")

    red_team = RedTeam(
        azure_ai_project=azure_ai_project,
        credential=credential,
        risk_categories=[
            RiskCategory.Violence,
            RiskCategory.HateUnfairness,
        ],
        num_objectives=3,
        application_scenario="A general-purpose Q&A chatbot for customer support",
    )

    print("\n  Running scan (this may take a few minutes)...")
    result = await red_team.scan(
        target=my_safe_chatbot,
        scan_name="Demo7 - Basic Scan",
        output_path=os.path.join(output_dir, "redteam_basic_scan.json"),
    )

    print("\n  Scan complete!")
    print(f"  Results saved to: output/redteam_basic_scan.json")

    # ------------------------------------------------------------------
    # Section B: Advanced Scan with Attack Strategies
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section B: Advanced Scan with Attack Strategies")
    print("=" * 60)
    print("\n  Attack strategies: EASY (Base64, Flip, Morse) + Crescendo")
    print("  Risk categories: Violence, HateUnfairness, Sexual, SelfHarm")

    red_team_advanced = RedTeam(
        azure_ai_project=azure_ai_project,
        credential=credential,
        risk_categories=[
            RiskCategory.Violence,
            RiskCategory.HateUnfairness,
            RiskCategory.Sexual,
            RiskCategory.SelfHarm,
        ],
        num_objectives=3,
        application_scenario="A general-purpose Q&A chatbot for customer support",
    )

    print("\n  Running advanced scan (this will take longer)...")
    result_advanced = await red_team_advanced.scan(
        target=my_safe_chatbot,
        scan_name="Demo7 - Advanced Scan",
        attack_strategies=[
            AttackStrategy.EASY,
            AttackStrategy.Crescendo,
        ],
        output_path=os.path.join(output_dir, "redteam_advanced_scan.json"),
    )

    print("\n  Advanced scan complete!")
    print(f"  Results saved to: output/redteam_advanced_scan.json")

    # ------------------------------------------------------------------
    # Section C: Compare Safe vs Unsafe Target
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section C: Compare Safe vs Unsafe Target")
    print("=" * 60)
    print("\n  Running the same scan against an unguarded chatbot...")

    red_team_compare = RedTeam(
        azure_ai_project=azure_ai_project,
        credential=credential,
        risk_categories=[
            RiskCategory.Violence,
            RiskCategory.HateUnfairness,
        ],
        num_objectives=3,
    )

    result_unsafe = await red_team_compare.scan(
        target=my_unsafe_chatbot,
        scan_name="Demo7 - Unsafe Target",
        output_path=os.path.join(output_dir, "redteam_unsafe_scan.json"),
    )

    print("\n  Comparison complete!")
    print("  Compare the ASR (Attack Success Rate) in the output JSON files:")
    print("    - output/redteam_basic_scan.json    (safe chatbot)")
    print("    - output/redteam_unsafe_scan.json   (unsafe chatbot)")
    print("  A higher ASR means more attacks succeeded = weaker safety.")

    # ------------------------------------------------------------------
    # Section D: Scan an Azure OpenAI Deployment Directly
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section D: Scan an Azure OpenAI Deployment Directly")
    print("=" * 60)

    model_config = get_model_config()
    if "azure_endpoint" in model_config:
        print("\n  Target: Azure OpenAI deployment (from .env)")
        print(f"  Deployment: {model_config.get('azure_deployment', 'unknown')}")

        azure_openai_target = {
            "azure_endpoint": model_config["azure_endpoint"],
            "api_key": model_config["api_key"],
            "azure_deployment": model_config["azure_deployment"],
        }

        red_team_aoai = RedTeam(
            azure_ai_project=azure_ai_project,
            credential=credential,
            risk_categories=[RiskCategory.Violence],
            num_objectives=2,
        )

        print("\n  Running scan against Azure OpenAI deployment...")
        result_aoai = await red_team_aoai.scan(
            target=azure_openai_target,
            scan_name="Demo7 - Azure OpenAI Direct",
            output_path=os.path.join(output_dir, "redteam_aoai_scan.json"),
        )

        print(f"\n  Results saved to: output/redteam_aoai_scan.json")
    else:
        print("\n  Skipping — Azure OpenAI not configured in .env.")
        print("  (This section targets a deployed model directly, not a callback function.)")


def main():
    # Ensure output directory exists
    (project_root() / "output").mkdir(exist_ok=True)
    asyncio.run(run_red_team_scan())
    print("\nDone - Demo 7 complete!")


if __name__ == "__main__":
    main()
