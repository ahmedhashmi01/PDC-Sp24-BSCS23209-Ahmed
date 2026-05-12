"""
Circuit Breaker Test Script
Run WHILE the FastAPI server is running.

Usage:
    python test_circuit_breaker.py
"""
import requests
import time

BASE_URL = "http://localhost:8000"

def fire_request(req_num):
    start = time.time()
    try:
        response = requests.post(
            f"{BASE_URL}/api/generate-challenge",
            json={"difficulty": "easy"},
            timeout=70
        )
        elapsed = round(time.time() - start, 2)
        data = response.json()
        is_fallback = data.get("fallback", False)
        student_header = response.headers.get("X-Student-ID", "MISSING ❌")

        print(f"  Request {req_num}: "
              f"status={response.status_code} | "
              f"time={elapsed}s | "
              f"fallback={is_fallback} | "
              f"X-Student-ID={student_header}")
        return elapsed

    except requests.exceptions.Timeout:
        elapsed = round(time.time() - start, 2)
        print(f"  Request {req_num}: ❌ TIMED OUT after {elapsed}s — server is blocked!")
        return elapsed
    except Exception as e:
        elapsed = round(time.time() - start, 2)
        print(f"  Request {req_num}: ❌ ERROR — {e}")
        return elapsed


def run_test(label, num_requests=5):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"{'='*60}")
    times = []
    for i in range(1, num_requests + 1):
        t = fire_request(i)
        times.append(t)

    avg = round(sum(times) / len(times), 2)
    print(f"\n  Average response time : {avg}s")
    if avg < 5:
        print("  ✅ PASS — circuit breaker working, fallback returned fast")
    else:
        print("  ❌ FAIL — server is blocking on LLM call")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("  CIRCUIT BREAKER DEMONSTRATION")
    print("="*60)
    print("""
  HOW TO USE THIS SCRIPT:
  ─────────────────────────────────────────────────────
  STEP 1 — Show the BROKEN behaviour:
    In ai_generator.py → set CIRCUIT_BREAKER_ENABLED = False
    Restart server → run this script
    Expected: requests hang for ~60s each

  STEP 2 — Show the FIXED behaviour:
    In ai_generator.py → set CIRCUIT_BREAKER_ENABLED = True
    Restart server → run this script
    Expected: first 3 requests fail fast, then instant fallback
  ─────────────────────────────────────────────────────
""")
    input("  Press ENTER when the server is running to start the test...")
    run_test("Circuit Breaker Test — 5 sequential requests")
    print("\n  Check server terminal for CircuitBreaker state logs.\n")