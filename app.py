from uuid import uuid4

from dotenv import load_dotenv
from langgraph.types import Command

from graph.workflow import agent


def main() -> None:
    load_dotenv()

    print("\nAgentra — AI-Powered Customer Operations Agent")
    print("Type 'exit' to end the session.\n")

    customer_id = input("Customer ID (or press Enter for demo): ").strip()
    if not customer_id:
        customer_id = "DEMO-CUSTOMER"

    # Keep one thread ID during this CLI session so the checkpointer can
    # restore the same conversation after each turn and after an interrupt.
    config = {"configurable": {"thread_id": f"agentra-{uuid4().hex}"}}

    while True:
        query = input("\nYou: ").strip()
        if query.lower() in {"exit", "quit"}:
            print("Agentra: Goodbye!")
            break
        if not query:
            continue

        try:
            result = agent.invoke(
                {"query": query, "customer_id": customer_id},
                config=config,
            )

            pending_interrupts = result.get("__interrupt__", ())
            if pending_interrupts:
                details = pending_interrupts[0].value
                print("\nHUMAN REVIEW REQUIRED")
                print(details)
                decision = input("Reviewer decision (approved/rejected): ").strip().lower()
                result = agent.invoke(Command(resume=decision), config=config)

            print(f"\nAgentra: {result.get('final_response', 'No response was generated.')}")

        except Exception as exc:
            print(f"\nAgentra error: {exc}")


if __name__ == "__main__":
    main()
