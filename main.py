import httpx
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from circuit_breaker import CircuitBreaker

app = FastAPI(title="StudySync API")

# ── Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── REQUIREMENT: Custom middleware that adds X-Student-ID header to EVERY response
@app.middleware("http")
async def add_student_id_header(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Student-ID"] = "BSCS23185"
    return response

# ── Circuit Breaker instance (shared across requests)
# Trips after 3 failures, recovers after 15 seconds
cb = CircuitBreaker(failure_threshold=3, recovery_timeout=15)

# ─────────────────────────────────────────────
# Simulated LLM call — replace this URL with
# the real LLM endpoint in production
# ─────────────────────────────────────────────
def call_llm_api(topic: str):
    """
    Calls an external LLM API to generate study content.
    In this simulation, we hit a fake URL that always times out
    to demonstrate the failure scenario.
    """
    print(f"[LLM] Calling external LLM API for topic: '{topic}'")

    # Simulating a real HTTP call to an LLM service
    # In production this would be: https://api.openai.com/v1/... etc.
    response = httpx.post(
        "http://localhost:9999/fake-llm",  # deliberately broken URL
        json={"prompt": f"Generate study notes about {topic}"},
        timeout=5.0  # we set a short timeout — never wait forever
    )
    response.raise_for_status()
    return {"source": "llm", "content": response.json()}


# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "StudySync API is running", "student_id": "BSCS23185"}


@app.get("/study/generate")
def generate_study_content(topic: str = "general"):
    """
    Generate AI study content for a given topic.
    Protected by the Circuit Breaker — if the LLM is down,
    we return a fallback response immediately instead of hanging.
    """
    start = time.time()

    result = cb.call(call_llm_api, topic)

    elapsed = round(time.time() - start, 3)
    result["response_time_seconds"] = elapsed
    result["circuit_state"] = cb.get_state()["state"]

    return JSONResponse(content=result)


@app.get("/circuit/status")
def circuit_status():
    """Check the current state of the circuit breaker."""
    return cb.get_state()


@app.post("/circuit/reset")
def reset_circuit():
    """Manually reset the circuit breaker back to CLOSED (for demo/testing)."""
    cb.failure_count = 0
    cb.state = cb.CLOSED
    cb.last_failure_time = None
    return {"message": "Circuit breaker reset to CLOSED", "state": cb.get_state()}
