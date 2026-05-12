import time
import os
import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse

STUDENT_ID = "BSCS23209"

app = FastAPI(title="StudySync Circuit Breaker Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Student-ID"],
)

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


@app.get("/", response_class=HTMLResponse)
def serve_demo():
    with open(r"C:\Users\ComputerABC\Downloads\SecureAIApp-main\SecureAIApp-main\backend\demo.html", "r", encoding='utf-8') as f:
        return f.read()
@app.post("/demo/generate-challenge")
def generate_challenge(difficulty: str = "easy", response: Response = None):
    enabled = app_state["circuit_breaker_enabled"]
    print(f"\n[Request] difficulty={difficulty} | mode={'FIXED' if enabled else 'BROKEN'}")
    response.headers["X-Student-ID"] = STUDENT_ID

    if enabled:
        # FIXED: circuit breaker wraps and protects the call
        return circuit_breaker.call(mock_llm_call, difficulty)
    else:
        # BROKEN: no protection — always blocks for full 10s, no recovery
        print("[BROKEN] Blocking server thread for 10s — no circuit breaker!")
        time.sleep(10)
        return {
            "fallback": False,
            "title": "Server unprotected — blocked for 10s on every single request.",
            "options": [
                "No circuit breaker — every user waits 10 full seconds",
                "Server cannot handle other requests while blocked",
                "One failing LLM brings down the entire application",
                "This is exactly what the circuit breaker pattern solves"
            ],
            "correct_answer_id": 0
        }

@app.get("/demo/circuit-status")
def circuit_status(response: Response):
    response.headers["X-Student-ID"] = STUDENT_ID
    return {**circuit_breaker.status(), "cb_enabled": app_state["circuit_breaker_enabled"]}

@app.post("/demo/set-mode")
def set_mode(mode: str, response: Response):
    if mode not in ("broken", "fixed"):
        return JSONResponse(status_code=400, content={"error": "mode must be broken or fixed"})
    app_state["circuit_breaker_enabled"] = (mode == "fixed")
    circuit_breaker.reset()
    print(f"\n[Mode] Switched to {mode.upper()}")
    response.headers["X-Student-ID"] = STUDENT_ID
    return {"mode": mode, "cb_enabled": app_state["circuit_breaker_enabled"]}

if __name__ == "__main__":
    print(f"\n[Demo] Server running at http://localhost:8001")
    print(f"[Demo] Open http://localhost:8001 in your browser")
    print(f"[Demo] Student ID: {STUDENT_ID}\n")
    uvicorn.run(app, host="0.0.0.0", port=8001)
