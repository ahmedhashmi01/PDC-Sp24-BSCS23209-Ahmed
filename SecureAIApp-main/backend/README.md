Ahmed Abdullah Hashmi | Student ID: BSCS23209

## How to Run

### Prerequisites
- Python 3.13
- uv package manager (`pip install uv`)

### Run the Circuit Breaker Demo
```bash
cd backend
uv run python demo_server.py
```
Then open http://localhost:8001 in your browser.

### Run the Original App
```bash
cd backend
uv run python server.py
```

### Run Tests
```bash
cd backend
uv run python test_circuit_breaker.py
```