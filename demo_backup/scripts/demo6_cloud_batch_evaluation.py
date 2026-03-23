"""
Demo 6: Cloud Batch Evaluation (Tier 4 — Microsoft Foundry)
============================================================
Demonstrates running evaluations in the cloud using the azure-ai-projects SDK.
This allows evaluation at scale without local compute and provides results
in the Microsoft Foundry portal.

Requires:
  - Microsoft Foundry project endpoint (AZURE_AI_PROJECT_ENDPOINT)
  - Azure CLI login (az login) for DefaultAzureCredential
  - azure-ai-projects package

Usage:
    python scripts/demo6_cloud_batch_evaluation.py
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import get_project_endpoint, project_root


def main():
    print("Demo 6: Cloud Batch Evaluation (Tier 4)")
    print("=" * 60)

    endpoint = get_project_endpoint()
    if endpoint is None:
        print(
            "\nThis demo requires an Microsoft Foundry project endpoint.\n"
            "Please configure AZURE_AI_PROJECT_ENDPOINT in your .env file.\n"
            "Format: https://<account>.services.ai.azure.com/api/projects/<project>\n"
            "\nThen run: az login\n"
            "\nSkipping cloud evaluation demos."
        )
        return

    from azure.ai.projects import AIProjectClient
    from azure.identity import DefaultAzureCredential

    credential = DefaultAzureCredential()
    project_client = AIProjectClient(endpoint=endpoint, credential=credential)

    data_path = str(project_root() / "data" / "sample_qa.jsonl")

    # ------------------------------------------------------------------
    # Section A: Upload Dataset
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section A: Upload Dataset")
    print("=" * 60)

    print(f"\n  Uploading {data_path}...")
    dataset = project_client.datasets.upload_file(
        name="demo-eval-data",
        version="1",
        file_path=data_path,
    )
    print(f"  Dataset ID: {dataset.id}")
    print(f"  Dataset name: {dataset.name}")

    # ------------------------------------------------------------------
    # Section B: Create Evaluation with Built-in Evaluators
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section B: Cloud Evaluation with Built-in Evaluators")
    print("=" * 60)

    print("\n  Creating evaluation run...")
    evaluation = project_client.evaluations.create(
        data={"type": "dataset", "id": dataset.id},
        evaluators={
            "coherence": {
                "id": "azureml://registries/azureml/models/Coherence-Evaluator/versions/1",
            },
            "fluency": {
                "id": "azureml://registries/azureml/models/Fluency-Evaluator/versions/1",
            },
            "relevance": {
                "id": "azureml://registries/azureml/models/Relevance-Evaluator/versions/1",
            },
        },
        data_mapping={
            "query": "${data.query}",
            "response": "${data.response}",
            "context": "${data.context}",
        },
        display_name="Demo 6 — Cloud Batch Evaluation",
        description="Evaluation run from Microsoft Foundry demo project",
    )

    print(f"  Evaluation ID: {evaluation.id}")
    print(f"  Status: {evaluation.status}")

    # ------------------------------------------------------------------
    # Section C: Poll for Completion
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("Section C: Waiting for Results")
    print("=" * 60)

    print("\n  Polling for completion...")
    while evaluation.status in ("Running", "Queued", "NotStarted"):
        print(f"    Status: {evaluation.status}...")
        time.sleep(10)
        evaluation = project_client.evaluations.get(evaluation.id)

    print(f"\n  Final status: {evaluation.status}")

    if evaluation.status == "Completed":
        # ------------------------------------------------------------------
        # Section D: Retrieve and Display Results
        # ------------------------------------------------------------------
        print("\n" + "=" * 60)
        print("Section D: Results")
        print("=" * 60)

        metrics = evaluation.properties.get("metrics", {})
        if metrics:
            print("\n  Aggregate Metrics:")
            for key, value in sorted(metrics.items()):
                if isinstance(value, (int, float)):
                    print(f"    {key}: {value:.4f}")
                else:
                    print(f"    {key}: {value}")

        print(
            f"\n  View full results in the Microsoft Foundry portal:"
            f"\n  {endpoint}/evaluations/{evaluation.id}"
        )
    else:
        print(f"\n  Evaluation did not complete successfully: {evaluation.status}")
        if hasattr(evaluation, "error"):
            print(f"  Error: {evaluation.error}")


if __name__ == "__main__":
    main()
    print("\nDone - Demo 6 complete!")
