import time
from .circuit_breaker import circuit_breaker

# ─── Toggle this to demo BEFORE and AFTER ───────────────────────────────────
CIRCUIT_BREAKER_ENABLED = False   # Set False to show the broken behaviour
# ────────────────────────────────────────────────────────────────────────────

def _mock_llm_call(difficulty: str):
    """
    Simulates an LLM API that is down and hangs for 60 seconds.
    In a real app this would be: client.chat.completions.create(...)
    """
    print(f"[MockLLM] Calling LLM for difficulty={difficulty}...")
    time.sleep(60)          # simulates OpenAI timeout — server blocks here
    return {"title": "Real response", "options": [], "correct_answer_id": 0, "explanation": ""}


def generate_challenge_with_ai(difficulty: str):
    if CIRCUIT_BREAKER_ENABLED:
        # FIXED: circuit breaker wraps the call
        print("[AI] Circuit breaker ENABLED")
        return circuit_breaker.call(_mock_llm_call, difficulty)
    else:
        # BROKEN: direct blocking call — hangs entire server
        print("[AI] Circuit breaker DISABLED — calling LLM directly")
        return _mock_llm_call(difficulty)
