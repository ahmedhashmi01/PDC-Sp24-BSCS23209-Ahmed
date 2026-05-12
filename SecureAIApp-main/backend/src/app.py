"""
Circuit Breaker Demo Server — FastAPI backend
Run this first, then open demo.html in your browser.

Usage:
    cd backend
    uv run python demo_server.py
"""
import time
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI(title="StudySync Circuit Breaker Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Student-ID"],
)

@app.middleware("http")
async def add_student_id_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Student-ID"] = "YOUR-ACTUAL-STUDENT-ID"
    return response

class CircuitBreaker:
    def __init__(self, failure_threshold=3, recovery_timeout=15):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.state = "closed"
        self.last_failure_time = None

    def call(self, func, *args, **kwargs):
        if self.state == "open":
            if time.time() - self.last_failure_time > self.recovery_timeout:
                print("[CircuitBreaker] HALF-OPEN — testing recovery...")
                self.state = "half-open"
            else:
                print("[CircuitBreaker] OPEN — returning fallback immediately")
                return self._fallback()
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure(str(e))
            return self._fallback()

    def _on_success(self):
        print("[CircuitBreaker] Success — reset to CLOSED")
        self.failures = 0
        self.state = "closed"

    def _on_failure(self, err):
        self.failures += 1
        self.last_failure_time = time.time()
        print(f"[CircuitBreaker] Failure {self.failures}/{self.failure_threshold}: {err}")
        if self.failures >= self.failure_threshold:
            self.state = "open"
            print("[CircuitBreaker] OPEN — circuit tripped!")

    def _fallback(self):
        return {
            "fallback": True,
            "title": "LLM service unavailable. Circuit breaker prevented server hang.",
            "options": [
                "Circuit is open due to repeated LLM failures",
                "Requests return immediately instead of hanging",
                "Server stays responsive for all other users",
                "Circuit resets automatically after 15 seconds"
            ],
            "correct_answer_id": 0,
            "explanation": "Fallback response — AI service is down."
        }

    def reset(self):
        self.failures = 0
        self.state = "closed"
        self.last_failure_time = None

    def status(self):
        return {"state": self.state, "failures": self.failures, "threshold": self.failure_threshold}

circuit_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=15)
app_state = {"circuit_breaker_enabled": True}

def mock_llm_call(difficulty: str):
    print(f"[MockLLM] Calling LLM for difficulty={difficulty}... (hanging 10s)")
    time.sleep(10)
    raise Exception("LLM API timeout — connection failed after 10s")

@app.post("/demo/generate-challenge")
def generate_challenge(difficulty: str = "easy"):
    enabled = app_state["circuit_breaker_enabled"]
    print(f"\n[Request] difficulty={difficulty} | cb_enabled={enabled}")
    if enabled:
        result = circuit_breaker.call(mock_llm_call, difficulty)
    else:
        try:
            result = mock_llm_call(difficulty)
        except Exception as e:
            result = {"fallback": False, "title": f"Server hung: {str(e)}", "options": [], "correct_answer_id": 0}
    return JSONResponse(content=result)

@app.get("/demo/circuit-status")
def circuit_status():
    return {**circuit_breaker.status(), "cb_enabled": app_state["circuit_breaker_enabled"]}

@app.post("/demo/set-mode")
def set_mode(mode: str):
    if mode not in ("broken", "fixed"):
        return JSONResponse(status_code=400, content={"error": "mode must be broken or fixed"})
    app_state["circuit_breaker_enabled"] = (mode == "fixed")
    circuit_breaker.reset()
    print(f"\n[Mode] Switched to {mode.upper()} — cb_enabled={app_state['circuit_breaker_enabled']}")
    return {"mode": mode, "cb_enabled": app_state["circuit_breaker_enabled"]}

if __name__ == "__main__":
    print("\n[Demo] Server at http://localhost:8001")
    print("[Demo] Open demo.html — use the buttons to toggle modes live\n")
    uvicorn.run(app, host="0.0.0.0", port=8001)
