import random
from dataclasses import dataclass


@dataclass(slots=True)
class ProcessResult:
    status: str
    reason: str | None = None


def simulate_widget(
    *,
    name: str,
    complexity_score: int,
    rng: random.Random | None = None,
) -> ProcessResult:
    """
    Rule order:
    1) If name contains palindrome len>=3 => guaranteed success.
    2) Else if complexity_score is prime => 15% chance of failure (Quantum Decoherence).
    3) Else => random 80% success.
    """
    rng = rng or random

    # Rule 1 (highest priority)
    palindrome_met = contains_palindrome_len3_plus(name)
    if palindrome_met:
        return ProcessResult(status="success")

    # Rule 2 (only if palindrome rule NOT met)
    if is_prime(complexity_score):
        if rng.random() < 0.15:
            return ProcessResult(status="failed", reason="Quantum Decoherence")
        return ProcessResult(status="success")

    # Rule 3 (fallback)
    if rng.random() < 0.80:
        return ProcessResult(status="success")

    return ProcessResult(status="failed")


def contains_palindrome_len3_plus(text: str) -> bool:
    text = text.lower()

    for i in range(len(text)):
        for j in range(i + 3, len(text) + 1):
            substring = text[i:j]
            if substring == substring[::-1]:
                return True

    return False


def is_prime(n: int) -> bool:
    if n < 2:
        return False

    for divisor in range(2, int(n**0.5) + 1):
        if n % divisor == 0:
            return False

    return True
