import os
import re
from typing import Any


def parse_refund_amount(value: Any) -> float | None:
    """Convert a customer-provided amount into a number, if present."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)

    cleaned = re.sub(r"[^0-9.]", "", str(value).replace(",", ""))
    if not cleaned:
        return None

    try:
        return float(cleaned)
    except ValueError:
        return None


def evaluate_refund_request(entities: dict[str, Any]) -> dict[str, Any]:
    """
    Apply a demo approval threshold.

    This does not determine legal/business refund eligibility and never issues
    a payment. A real deployment must replace this with an approved policy and
    payment-provider integration.
    """
    amount = parse_refund_amount(entities.get("refund_amount"))
    if amount is None:
        return {
            "refund_amount": None,
            "refund_status": "amount_required",
            "approval_required": False,
            "approval_status": "not_required",
        }

    threshold = float(os.getenv("REFUND_APPROVAL_THRESHOLD", "3000"))
    requires_approval = amount > threshold

    return {
        "refund_amount": amount,
        "refund_status": "awaiting_human_review",
        "approval_required": requires_approval,
        "approval_status": "pending" if requires_approval else "not_required",
    }
