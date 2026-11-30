from graph.state import AgentState


def router(state: AgentState) -> str:
    """Choose the workflow node matching the classifier intent."""
    routes = {
        "billing": "Billing_node",
        "ticket": "Ticket_node",
        "knowledge": "Rag_node",
        "general": "Final_response_node",
    }
    return routes.get(state.intent, "Final_response_node")


def approval_router(state: AgentState) -> str:
    """Send higher-value demo refund inquiries for human review."""
    return (
        "Human_Approval_Node"
        if state.approval_required
        else "Final_response_node"
    )
