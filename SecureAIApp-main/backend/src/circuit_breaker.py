import time

class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=15):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.state = "closed"       # closed → open → half-open → closed
        self.last_failure_time = None

    def call(self, func, *args, **kwargs):
        if self.state == "open":
            # Check if recovery window has passed
            if time.time() - self.last_failure_time > self.recovery_timeout:
                print("[CircuitBreaker] State: HALF-OPEN — testing recovery...")
                self.state = "half-open"
            else:
                print("[CircuitBreaker] State: OPEN — returning fallback immediately")
                return self._fallback()

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            return self._fallback()

    def _on_success(self):
        print("[CircuitBreaker] Call succeeded — resetting to CLOSED")
        self.failures = 0
        self.state = "closed"

    def _on_failure(self):
        self.failures += 1
        self.last_failure_time = time.time()
        print(f"[CircuitBreaker] Failure {self.failures}/{self.failure_threshold}")
        if self.failures >= self.failure_threshold:
            self.state = "open"
            print("[CircuitBreaker] Threshold reached — State: OPEN")

    def _fallback(self):
        return {
            "title": "Service temporarily unavailable. Please try again shortly.",
            "options": [
                "The LLM service is currently down",
                "Try again in a few seconds",
                "Contact support if this persists",
                "Check service status"
            ],
            "correct_answer_id": 0,
            "explanation": "The AI service is experiencing issues. Your quota has not been used.",
            "fallback": True
        }

# Single shared instance used across all requests
circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=15)
