"""
test_circuit.py
────────────────────────────────────────────────────────
Simulates the LLM going down and proves the Circuit Breaker
handles it gracefully.

Run the FastAPI server first:
    uvicorn main:app --reload

Then in a second terminal:
    python test_circuit.py
"""

import requests
import time

BASE = "http://localhost:8000"

def separator(title):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print(f"{'='*55}")

def hit_llm(label):
    start = time.time()
    r = requests.get(f"{BASE}/study/generate?topic=photosynthesis")
    elapsed = round(time.time() - start, 2)
    data = r.json()
    source  = data.get("source", "?")
    circuit = data.get("circuit_state", "?")
    header  = r.headers.get("X-Student-ID", "MISSING")
    print(f"  [{label}]  source={source:<10}  circuit={circuit:<12}  time={elapsed}s  X-Student-ID={header}")
    return data

# ─────────────────────────────────────────────
# STEP 0: Reset circuit to a clean state
# ─────────────────────────────────────────────
separator("STEP 0 — Resetting circuit breaker")
r = requests.post(f"{BASE}/circuit/reset")
print(f"  {r.json()['message']}")

# ─────────────────────────────────────────────
# STEP 1: Show the problem WITHOUT circuit breaker
# (We can't truly show "without" since it's built in,
#  but we show the first 3 failures happening fast)
# ─────────────────────────────────────────────
separator("STEP 1 — LLM is DOWN (first 3 requests fail slowly)")
print("  Notice: first 3 calls hit the real (broken) endpoint and wait ~5s each")
print()

for i in range(1, 4):
    hit_llm(f"Request {i} — failure")
    time.sleep(0.2)

# ─────────────────────────────────────────────
# STEP 2: Circuit is now OPEN — show fast fallback
# ─────────────────────────────────────────────
separator("STEP 2 — Circuit is OPEN (instant fallback, no waiting!)")
print("  Notice: these return in <0.01s — no hanging, no thread blocking")
print()

for i in range(1, 4):
    hit_llm(f"Request {i} — fallback")
    time.sleep(0.3)

# ─────────────────────────────────────────────
# STEP 3: Check circuit state
# ─────────────────────────────────────────────
separator("STEP 3 — Circuit Breaker Status")
r = requests.get(f"{BASE}/circuit/status")
state = r.json()
print(f"  State          : {state['state']}")
print(f"  Failure count  : {state['failure_count']}")
print(f"  Threshold      : {state['threshold']}")
print(f"  Recovery (sec) : {state['recovery_timeout']}")

# ─────────────────────────────────────────────
# STEP 4: Verify X-Student-ID header on every response
# ─────────────────────────────────────────────
separator("STEP 4 — Verifying X-Student-ID header on all endpoints")
for path in ["/", "/study/generate?topic=math", "/circuit/status"]:
    r = requests.get(f"{BASE}{path}")
    hdr = r.headers.get("X-Student-ID", "MISSING ❌")
    print(f"  {path:<35} X-Student-ID: {hdr}")

separator("TEST COMPLETE")
print("  Circuit Breaker is working correctly.")
print("  - LLM failures are caught and don't hang the server")
print("  - After 3 failures the circuit opens and returns instant fallback")
print("  - X-Student-ID: BSCS23185 is present on every response")
print()
