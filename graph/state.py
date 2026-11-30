from typing import Any

from pydantic import BaseModel, Field


class AgentState(BaseModel):
    """State shared by all nodes in an Agentra workflow."""

    query: str = ""
    customer_id: str = ""

    intent: str = "general"
    confidence: float = 0.0
    entities: dict[str, Any] = Field(default_factory=dict)

    retrieved_docs: str = ""
    final_rag_response: str = ""

    refund_amount: float | None = None
    refund_status: str = "not_started"
    approval_required: bool = False
    approval_status: str = "not_required"

    ticket_ids: list[str] = Field(default_factory=list)
    ticket_details: dict[str, Any] = Field(default_factory=dict)

    final_response: str = ""
    chat_history: list[dict[str, str]] = Field(default_factory=list)
