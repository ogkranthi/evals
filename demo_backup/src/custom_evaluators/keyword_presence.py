"""Code-based custom evaluator: checks if required keywords appear in the response."""


class KeywordPresenceEvaluator:
    """Evaluates whether specified keywords are present in the response.

    Useful for checking that responses mention required terms, entities,
    or concepts.
    """

    def __init__(self, keywords: list[str]):
        if not keywords:
            raise ValueError("keywords list must not be empty")
        self.keywords = keywords

    def __call__(self, *, response: str, **kwargs) -> dict:
        response_lower = response.lower()
        found = [kw for kw in self.keywords if kw.lower() in response_lower]
        missing = [kw for kw in self.keywords if kw.lower() not in response_lower]
        score = len(found) / len(self.keywords)

        return {
            "keyword_score": score,
            "keywords_found": found,
            "keywords_missing": missing,
        }
