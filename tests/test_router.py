from graph.router import approval_router, router
from graph.state import AgentState


def test_router_sends_billing_to_billing_node():
    assert router(AgentState(intent="billing")) == "Billing_node"


def test_router_sends_ticket_to_ticket_node():
    assert router(AgentState(intent="ticket")) == "Ticket_node"


def test_router_sends_knowledge_to_rag_node():
    assert router(AgentState(intent="knowledge")) == "Rag_node"


def test_router_sends_general_to_final_response():
    assert router(AgentState(intent="general")) == "Final_response_node"


def test_unknown_intent_uses_final_response():
    assert router(AgentState(intent="unknown")) == "Final_response_node"


def test_approval_router_requires_human_review():
    state = AgentState(approval_required=True)
    assert approval_router(state) == "Human_Approval_Node"


def test_approval_router_skips_human_review_when_not_required():
    state = AgentState(approval_required=False)
    assert approval_router(state) == "Final_response_node"
