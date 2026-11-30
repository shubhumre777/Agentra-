from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from graph.nodes import (
    Billing_node,
    Classifier_Node,
    Final_response_node,
    Human_Approval_Node,
    Rag_node,
    Ticket_node,
)
from graph.router import approval_router, router
from graph.state import AgentState


def build_graph():
    """Build and compile the Agentra workflow with in-memory checkpoints."""
    workflow = StateGraph(AgentState)

    workflow.add_node("Classifier_Node", Classifier_Node)
    workflow.add_node("Billing_node", Billing_node)
    workflow.add_node("Ticket_node", Ticket_node)
    workflow.add_node("Rag_node", Rag_node)
    workflow.add_node("Human_Approval_Node", Human_Approval_Node)
    workflow.add_node("Final_response_node", Final_response_node)

    workflow.add_edge(START, "Classifier_Node")

    workflow.add_conditional_edges(
        "Classifier_Node",
        router,
        {
            "Billing_node": "Billing_node",
            "Ticket_node": "Ticket_node",
            "Rag_node": "Rag_node",
            "Final_response_node": "Final_response_node",
        },
    )

    workflow.add_conditional_edges(
        "Billing_node",
        approval_router,
        {
            "Human_Approval_Node": "Human_Approval_Node",
            "Final_response_node": "Final_response_node",
        },
    )

    workflow.add_edge("Human_Approval_Node", "Final_response_node")
    workflow.add_edge("Ticket_node", "Final_response_node")
    workflow.add_edge("Rag_node", "Final_response_node")
    workflow.add_edge("Final_response_node", END)

    # InMemorySaver is suitable for local learning and demos. It is cleared
    # when the Python process exits; use a durable checkpointer for production.
    checkpointer = InMemorySaver()
    return workflow.compile(checkpointer=checkpointer)


agent = build_graph()
