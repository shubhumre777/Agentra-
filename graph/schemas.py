from typing import Any, Literal

from pydantic import BaseModel, Field


class Classification(BaseModel):
    """Structured output expected from the intent classifier."""

    intent: Literal["knowledge", "billing", "ticket", "general"] = Field(
        description="The best matching customer-support intent."
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Classifier confidence between 0 and 1."
    )
    entities: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Useful extracted details. For billing, include refund_amount as a "
            "number when the customer explicitly provides one. Do not invent it."
        ),
    )
    reason: str = Field(description="Brief explanation for the classification.")
