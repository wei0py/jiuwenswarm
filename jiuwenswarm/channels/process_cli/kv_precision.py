"""Task-level KV precision classification for an explicit Feilian connection."""

from uuid import uuid4


def classify_precision(prompt: str) -> tuple[str, str]:
    """Return the placeholder's difficulty and requested KV precision."""
    length = len(prompt.strip())
    if length == 0:
        return "unknown", "bf16"
    if length <= 512:
        return "simple", "bf16"
    if length <= 2048:
        return "medium", "bf16"
    return "hard", "bf16"


def build_agent_hint(prompt: str) -> dict[str, str]:
    """Build one hint for all model calls in this CLI task."""
    difficulty, precision = classify_precision(prompt)
    return {
        "task_id": f"task-{uuid4().hex}",
        "session_id": f"session-{uuid4().hex}",
        "policy_id": "placeholder-v1",
        "difficulty": difficulty,
        "requested_kv_precision": precision,
    }
