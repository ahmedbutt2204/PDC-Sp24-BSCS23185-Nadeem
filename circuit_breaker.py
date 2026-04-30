import time

class CircuitBreaker:
    """
    A simple Circuit Breaker with 3 states:
    - CLOSED  : everything is fine, requests go through
    - OPEN    : too many failures, requests are blocked immediately
    - HALF-OPEN: cooldown passed, one test request is allowed through
    """

    CLOSED    = "CLOSED"
    OPEN      = "OPEN"
    HALF_OPEN = "HALF-OPEN"

    def __init__(self, failure_threshold=3, recovery_timeout=15):
        self.failure_threshold = failure_threshold   # how many failures before tripping
        self.recovery_timeout  = recovery_timeout    # seconds to wait before trying again
        self.failure_count     = 0
        self.state             = self.CLOSED
        self.last_failure_time = None

    def call(self, func, *args, **kwargs):
        """
        Try to call func. If the circuit is OPEN, return fallback immediately.
        If it fails, record the failure and maybe trip the circuit.
        """

        # ── If circuit is OPEN, check if cooldown has passed
        if self.state == self.OPEN:
            elapsed = time.time() - self.last_failure_time
            if elapsed >= self.recovery_timeout:
                print(f"[CircuitBreaker] Cooldown passed. Switching to HALF-OPEN.")
                self.state = self.HALF_OPEN
            else:
                remaining = int(self.recovery_timeout - elapsed)
                print(f"[CircuitBreaker] Circuit is OPEN. Blocking call. Retry in {remaining}s.")
                return self._fallback()

        # ── Try the actual call (CLOSED or HALF-OPEN)
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure(e)
            return self._fallback()

    def _on_success(self):
        print(f"[CircuitBreaker] Call succeeded. Resetting to CLOSED.")
        self.failure_count = 0
        self.state = self.CLOSED

    def _on_failure(self, error):
        self.failure_count += 1
        self.last_failure_time = time.time()
        print(f"[CircuitBreaker] Failure #{self.failure_count}: {error}")

        if self.failure_count >= self.failure_threshold:
            self.state = self.OPEN
            print(f"[CircuitBreaker] Threshold reached! Circuit is now OPEN.")

    def _fallback(self):
        return {
            "source"  : "fallback",
            "message" : "AI content is temporarily unavailable. Here are some general study tips: break your study sessions into 25-minute focused blocks, review notes within 24 hours, and use active recall instead of re-reading.",
            "status"  : "circuit_open"
        }

    def get_state(self):
        return {
            "state"          : self.state,
            "failure_count"  : self.failure_count,
            "threshold"      : self.failure_threshold,
            "recovery_timeout": self.recovery_timeout
        }
