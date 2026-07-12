class RetryManager:

    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self.attempts = 0
        self.history = []

    def can_retry(self) -> bool:
        return self.attempts < self.max_retries

    def record_attempt(self, error_info: dict, fix_suggestion: str, success: bool):
        self.attempts += 1
        self.history.append({
            "attempt": self.attempts,
            "error": error_info.get("message") if error_info else "Unknown error",
            "fix": fix_suggestion,
            "success": success
        })

    def get_report(self) -> list:
        return self.history
