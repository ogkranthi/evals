"""Code-based custom evaluator: measures response length."""


class AnswerLengthEvaluator:
    """Evaluates the length of a response in characters and words.

    This is a simple code-based evaluator that demonstrates the custom
    evaluator contract: a class with __call__ returning a dict.
    """

    def __init__(self, min_length: int = 0, max_length: int = None):
        self.min_length = min_length
        self.max_length = max_length

    def __call__(self, *, response: str, **kwargs) -> dict:
        char_count = len(response)
        word_count = len(response.split())

        result = {
            "answer_length_chars": char_count,
            "answer_length_words": word_count,
        }

        # Optional pass/fail based on length bounds
        if self.min_length or self.max_length:
            in_range = char_count >= self.min_length
            if self.max_length:
                in_range = in_range and char_count <= self.max_length
            result["answer_length_pass"] = in_range

        return result
