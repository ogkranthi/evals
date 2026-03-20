"""Code-based custom evaluator: checks if a response is valid JSON."""

import json


class JSONValidityEvaluator:
    """Evaluates whether the response is valid JSON.

    Useful for evaluating structured output from LLMs that are expected
    to return JSON.
    """

    def __call__(self, *, response: str, **kwargs) -> dict:
        try:
            parsed = json.loads(response)
            return {
                "json_valid": True,
                "json_score": 1.0,
                "json_type": type(parsed).__name__,
            }
        except json.JSONDecodeError as e:
            return {
                "json_valid": False,
                "json_score": 0.0,
                "json_error": str(e),
            }
