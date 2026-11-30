from uuid import uuid4
from typing import Any


def create_ticket(customer_id: str, description: str) -> dict[str, Any]:
    """
    Create a demo ticket record.

    The record is returned to the graph and checkpointed with its state. It is
    not written to an external ticketing system or database.
    """
    ticket_id = f"AGT-{uuid4().hex[:8].upper()}"
    return {
        "ticket_id": ticket_id,
        "customer_id": customer_id or "unknown",
        "description": description,
        "status": "open",
    }
