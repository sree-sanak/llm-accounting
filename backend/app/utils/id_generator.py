"""ID generation utilities."""

import uuid


def generate_receipt_id() -> str:
    """Generate unique receipt ID."""
    return f"rcpt_{uuid.uuid4().hex[:12]}"


def generate_request_id() -> str:
    """Generate unique request ID."""
    return f"req_{uuid.uuid4().hex[:12]}"


def generate_job_id() -> str:
    """Generate unique job ID."""
    return f"job_{uuid.uuid4().hex[:12]}"


def generate_task_id() -> str:
    """Generate unique task ID."""
    return f"task_{uuid.uuid4().hex[:12]}"
