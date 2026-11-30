import os
from functools import lru_cache

from langchain_groq import ChatGroq
from langgraph.types import interrupt

from graph.schemas import Classification
from graph.state import AgentState
from tools.billing import evaluate_refund_request
from tools.knowledge_base import retrieve_context
from tools.ticket import create_ticket


@lru_cache(maxsize=1)
def get_chat_model() -> ChatGroq:
    """Create one reusable Groq chat model instance per process."""
    if not os.getenv("GROQ_API_KEY"):
        raise EnvironmentError(
            "GROQ_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0,
    )


def Classifier_Node(state: AgentState) -> dict:
    """Classify the incoming customer query and extract useful entities."""
    structured_model = get_chat_model().with_structured_output(Classification)

    prompt = f"""
You are the intent classifier for Agentra, a customer operations assistant.

Choose exactly one intent:
- knowledge: questions about FAQs, product usage, policies, or account guidance
- billing: payments, invoices, subscriptions, cancellations, or refund requests
- ticket: the customer explicitly wants to report a problem or create a support ticket
- general: greetings or requests that do not fit the other categories

Extract only information explicitly stated by the customer. For billing, place
a stated refund amount in entities.refund_amount as a number. Never invent an
amount, customer ID, policy, or transaction detail.

Customer query: {state.query}
"""

    result = structured_model.invoke(prompt)
    return {
        "intent": result.intent,
        "confidence": result.confidence,
        "entities": result.entities,
    }


def Billing_node(state: AgentState) -> dict:
    """Evaluate a refund inquiry using the configurable demo threshold."""
    return evaluate_refund_request(state.entities)


def Ticket_node(state: AgentState) -> dict:
    """Create a demo support ticket and add it to the current graph state."""
    ticket = create_ticket(state.customer_id, state.query)
    return {
        "ticket_ids": [*state.ticket_ids, ticket["ticket_id"]],
        "ticket_details": ticket,
    }


def Rag_node(state: AgentState) -> dict:
    """Retrieve policy context from local PDFs and generate a grounded answer."""
    try:
        context = retrieve_context(state.query)
    except FileNotFoundError as exc:
        return {
            "retrieved_docs": "",
            "final_rag_response": str(exc),
        }
    except Exception:
        return {
            "retrieved_docs": "",
            "final_rag_response": (
                "I couldn't access the knowledge base right now. "
                "Please try again or contact a support representative."
            ),
        }

    prompt = f"""
You are Agentra, a careful customer-support assistant.
Answer the customer's question using only the supplied knowledge-base context.
Do not invent policies, prices, timelines, or account details.
When the context does not contain the answer, clearly say that you do not have
enough information and suggest contacting support.
Keep the answer clear and concise.

KNOWLEDGE-BASE CONTEXT:
{context}

CUSTOMER QUESTION:
{state.query}
"""

    response = get_chat_model().invoke(prompt)
    answer = response.content
    if not isinstance(answer, str):
        answer = str(answer)

    return {
        "retrieved_docs": context,
        "final_rag_response": answer,
    }


def Human_Approval_Node(state: AgentState) -> dict:
    """Pause the graph until a human approves or rejects the refund inquiry."""
    decision = interrupt(
        {
            "message": "A human decision is required for this refund inquiry.",
            "customer_id": state.customer_id,
            "refund_amount": state.refund_amount,
            "note": "This demo does not issue a refund or call a payment provider.",
        }
    )

    normalized = str(decision).strip().lower()
    if normalized not in {"approved", "rejected"}:
        raise ValueError("Resume decision must be 'approved' or 'rejected'.")

    return {"approval_status": normalized}


def Final_response_node(state: AgentState) -> dict:
    """Create the customer-facing response and append it to conversation history."""
    if state.intent == "knowledge":
        response = state.final_rag_response or (
            "I couldn't find enough information to answer that question."
        )

    elif state.intent == "billing":
        if state.refund_amount is None:
            response = (
                "Please share the refund amount so I can route your request "
                "through the appropriate review workflow."
            )
        elif state.approval_status == "rejected":
            response = (
                f"Your refund inquiry for {state.refund_amount:.2f} was not approved. "
                "No refund was processed."
            )
        elif state.approval_status == "approved":
            response = (
                f"Your refund inquiry for {state.refund_amount:.2f} was approved "
                "by a human reviewer. This demo does not process payments."
            )
        elif state.approval_required:
            response = (
                f"Your refund inquiry for {state.refund_amount:.2f} is awaiting "
                "human approval. No refund has been processed."
            )
        else:
            response = (
                f"Your refund inquiry for {state.refund_amount:.2f} has been "
                "recorded for review. No refund has been processed."
            )

    elif state.intent == "ticket":
        latest_ticket = state.ticket_ids[-1] if state.ticket_ids else "unavailable"
        response = (
            f"Your support ticket has been created. Ticket ID: {latest_ticket}. "
            "The ticket is stored in this demo session only."
        )

    else:
        response = "Hello! I'm Agentra. How can I help you today?"

    history = [
        *state.chat_history,
        {"role": "user", "content": state.query},
        {"role": "assistant", "content": response},
    ]
    return {
        "final_response": response,
        "chat_history": history,
    }
