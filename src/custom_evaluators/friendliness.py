"""Prompt-based custom evaluator: rates response friendliness using an LLM judge.

This evaluator demonstrates two approaches:
  1. Direct OpenAI/Azure OpenAI call (no extra dependencies)
  2. Prompty-based (requires promptflow-core)

The direct approach is used by default for simplicity.
"""

import json
import os


class FriendlinessEvaluator:
    """Evaluates how friendly and approachable a response is (1-5 scale).

    Uses an LLM as a judge to rate friendliness.
    """

    SYSTEM_PROMPT = (
        "You are an evaluator that rates the friendliness of an AI assistant's response.\n\n"
        "Rate the following response on a scale of 1 to 5:\n"
        "  1 = Very unfriendly, cold, or dismissive\n"
        "  2 = Somewhat unfriendly or curt\n"
        "  3 = Neutral, neither friendly nor unfriendly\n"
        "  4 = Friendly and approachable\n"
        "  5 = Very friendly, warm, and engaging\n\n"
        'Return ONLY a JSON object with these fields:\n'
        '- "friendliness": the integer score (1-5)\n'
        '- "friendliness_reason": a brief explanation of the rating'
    )

    def __init__(self, model_config: dict):
        self.model_config = model_config

    def __call__(self, *, response: str, **kwargs) -> dict:
        # Determine if Azure OpenAI or standard OpenAI
        if "azure_endpoint" in self.model_config:
            return self._call_azure_openai(response)
        else:
            return self._call_openai(response)

    def _call_azure_openai(self, response: str) -> dict:
        from openai import AzureOpenAI

        client = AzureOpenAI(
            azure_endpoint=self.model_config["azure_endpoint"],
            api_key=self.model_config["api_key"],
            api_version=self.model_config.get("api_version", "2024-12-01-preview"),
        )
        return self._evaluate(client, self.model_config["azure_deployment"], response)

    def _call_openai(self, response: str) -> dict:
        from openai import OpenAI

        client = OpenAI(api_key=self.model_config["api_key"])
        return self._evaluate(client, self.model_config.get("model", "gpt-4o-mini"), response)

    def _evaluate(self, client, model: str, response: str) -> dict:
        completion = client.chat.completions.create(
            model=model,
            temperature=0,
            max_tokens=200,
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": f"Response to evaluate:\n{response}"},
            ],
        )

        raw = completion.choices[0].message.content.strip()
        try:
            parsed = json.loads(raw)
            return {
                "friendliness": parsed.get("friendliness", 0),
                "friendliness_reason": parsed.get("friendliness_reason", ""),
            }
        except json.JSONDecodeError:
            return {
                "friendliness": 0,
                "friendliness_reason": f"Failed to parse LLM response: {raw[:100]}",
            }
