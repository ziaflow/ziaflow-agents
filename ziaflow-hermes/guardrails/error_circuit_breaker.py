"""
Ziaflow Error Circuit Breaker
Enforces maximum retry limits, detects infinite retry loops, and escalates to Telegram/user.
"""

import sys
import time
import json
import logging
import random
from typing import Callable, Any, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("CircuitBreaker")

MAX_TOTAL_ATTEMPTS = 2
FATAL_HTTP_CODES = {400, 401, 403, 404, 422}

class CircuitBreakerOpenException(Exception):
    """Raised when an operation exceeds maximum allowable attempts without recovery."""
    pass

def execute_with_circuit_breaker(
    operation_name: str,
    action: Callable[[], Any],
    max_attempts: int = MAX_TOTAL_ATTEMPTS,
    base_backoff_seconds: float = 2.0
) -> Any:
    """
    Executes a callable action. If an exception occurs:
    - Analyzes if the error is fatal (auth/bad request) -> breaks immediately.
    - If transient, retries up to max_attempts with jittered backoff (strictly 2 total attempts).
    - If attempts are exhausted, trips circuit breaker, logs incident, and raises CircuitBreakerOpenException.
    """
    attempts = 0

    while attempts < max_attempts:
        try:
            return action()
        except Exception as e:
            attempts += 1
            err_msg = str(e)
            
            # Check for non-retryable status codes or auth/permission errors
            is_fatal = any(
                f"status {code}" in err_msg.lower() or f"code {code}" in err_msg.lower() 
                for code in FATAL_HTTP_CODES
            ) or any(
                fatal_phrase in err_msg.lower() 
                for fatal_phrase in ["unauthorized", "forbidden", "permission denied", "invalid_api_key", "jwt expired"]
            )
            if is_fatal:
                logger.error(f"[CIRCUIT BREAKER] Fatal error in {operation_name} (non-retryable): {err_msg}")
                _escalate_failure(operation_name, err_msg, attempts, fatal=True)
                raise CircuitBreakerOpenException(f"Circuit tripped immediately for fatal error: {err_msg}") from e

            if attempts >= max_attempts:
                logger.error(f"[CIRCUIT BREAKER] {operation_name} tripped circuit breaker after {attempts} attempts (max {max_attempts}). Halting.")
                _escalate_failure(operation_name, err_msg, attempts, fatal=False)
                raise CircuitBreakerOpenException(f"Circuit tripped: {operation_name} exhausted {max_attempts} attempts: {err_msg}") from e

            jitter = random.uniform(0.1, 0.5)
            sleep_time = (base_backoff_seconds * attempts) + jitter
            logger.warning(f"[RETRY {attempts}/{max_attempts}] {operation_name} transient failure: {err_msg}. Retrying in {sleep_time:.2f}s...")
            time.sleep(sleep_time)

def _escalate_failure(operation_name: str, error_detail: str, attempts: int, fatal: bool):
    """Logs structured failure payload ready for Telegram or dashboard notification."""
    incident = {
        "event": "CIRCUIT_BREAKER_TRIPPED",
        "operation": operation_name,
        "attempts": attempts,
        "fatal": fatal,
        "error": error_detail,
        "timestamp": time.time(),
        "action_required": "Human intervention needed. Automated execution halted to prevent loop."
    }
    logger.critical(f"ESCALATION: {json.dumps(incident)}")

if __name__ == "__main__":
    # Self-test demonstration
    print("Testing Circuit Breaker...")
    state = {"count": 0}
    def failing_action():
        state["count"] += 1
        raise ValueError(f"Simulated API Timeout on attempt {state['count']}")

    try:
        execute_with_circuit_breaker("SimulatedAPICall", failing_action, max_attempts=2, base_backoff_seconds=0.1)
    except CircuitBreakerOpenException as cbe:
        print(f"Successfully caught expected circuit break: {cbe}")
