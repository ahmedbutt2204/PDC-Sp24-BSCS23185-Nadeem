Ahmed Nadeem | BSCS23185

# PDC-Sp24-BSCS23185-Nadeem

**Course:** Parallel and Distributed Computing — Assignment 2
**Problem Solved:** Problem 3 — Fault Tolerance (Circuit Breaker for LLM API)

---

## What This Does

This project fixes the StudySync bug where a slow or crashed external LLM API would freeze the entire FastAPI server.

The fix uses a **Circuit Breaker pattern**:
- After 3 consecutive LLM failures, the circuit **trips open**
- All further requests instantly get a **fallback response** — no waiting, no thread blocking
- After 15 seconds, the circuit tests recovery automatically
- Every API response includes the required `X-Student-ID: BSCS23185` header

---

## Project Structure

```
PDC-Sp24-BSCS23185-Nadeem/
├── main.py            # FastAPI app with Circuit Breaker + middleware
├── circuit_breaker.py # Circuit Breaker implementation (3 states)
├── test_circuit.py    # Test script — proves the fix works
├── requirements.txt   # Dependencies
└── README.md
```

---

## How to Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the server

```bash
uvicorn main:app --reload
```

Server runs at: `http://localhost:8000`

### 3. Run the test (in a second terminal)

```bash
python test_circuit.py
```

---

## How to Demo (for the video)

**Show the problem (without circuit breaker protection):**
- Hit `GET /study/generate?topic=math` 3 times
- Watch each request wait ~5 seconds and fail

**Show the fix (circuit breaker active):**
- After 3 failures, hit the same endpoint again
- Watch it return instantly with a fallback response
- Check `GET /circuit/status` — state will show `OPEN`

**Verify the required header:**
- Any response will show `X-Student-ID: BSCS23185` in the headers

---

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Health check |
| `/study/generate?topic=X` | GET | Generate study content (circuit breaker protected) |
| `/circuit/status` | GET | Check circuit breaker state |
| `/circuit/reset` | POST | Reset circuit to CLOSED (for testing) |

---

## Requirements

```
fastapi
uvicorn
httpx
requests
```
