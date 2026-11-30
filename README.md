# Agentra — AI-Powered Customer Operations Agent

**Intelligent Conversations. Automated Resolutions.**

Agentra is a modular customer-operations assistant built with Python, LangGraph, LangChain, and Retrieval-Augmented Generation (RAG). It routes customer requests to focused workflows for knowledge-base questions, billing/refund inquiries, and support-ticket creation, with human approval for sensitive refund decisions.

> **Project status:** Initial implementation scaffold. This repository is being built incrementally. Billing and ticket operations are demo workflows; they do not connect to a real payment gateway, CRM, or ticketing platform.

## What Agentra is designed to do

- **Understand customer intent** using structured LLM output.
- **Route requests** to knowledge, billing, ticket, or general-response workflows.
- **Answer policy questions** from PDF documents using retrieval-augmented generation.
- **Handle refund inquiries** with configurable demo approval thresholds and a human-in-the-loop checkpoint.
- **Create support-ticket records** with unique IDs (in the current demo, records remain in graph state).
- **Pause and resume workflows** using LangGraph interrupts and a checkpointer.
- **Maintain conversation execution state** by using a thread ID.

## Architecture

```text
Customer Query
     |
     v
Classifier Node
     |
     v
Intent Router
  |       |       |        |
  v       v       v        v
 RAG   Billing  Ticket   General
  |       |
  |       v
  |   Approval Router
  |       |
  |   Human Approval (interrupt/resume)
  |       |
  +-------+----------> Final Response
                          |
                         END
```

## Repository layout

```text
Agentra/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── graph/
│   ├── __init__.py
│   ├── state.py
│   ├── schemas.py
│   ├── nodes.py
│   ├── router.py
│   └── workflow.py
├── tools/
│   ├── __init__.py
│   ├── billing.py
│   ├── ticket.py
│   └── knowledge_base.py
├── data/
│   └── .gitkeep
└── tests/
    └── test_router.py
```

## Getting started

**Prerequisite:** Python 3.11 or newer.

### 1. Clone the repository

```bash
git clone https://github.com/shubhumre777/Agentra-.git
cd Agentra-
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
REFUND_APPROVAL_THRESHOLD=3000
```

Never commit your real `.env` file or API keys.

### 5. Add knowledge-base documents

Place the PDFs you are authorized to use inside `data/`. Agentra's RAG workflow indexes PDF files from this directory. Do not commit confidential customer documents or private company policies.

### 6. Run Agentra

```bash
python app.py
```

Run the automated tests with:

```bash
pytest -q
```

## Example requests

- “Can you explain the refund policy?”
- “I want to know whether cancelling my plan will automatically refund my last payment.”
- “I need help with a billing issue.”
- “Please create a support ticket because I cannot access my account.”

For refund requests above the configured demo threshold, Agentra pauses and asks for a human decision. Enter `approved` or `rejected` in the CLI to resume the same graph thread.

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `GROQ_API_KEY` | API key used by the chat model | Required |
| `GROQ_MODEL` | Groq model name | `openai/gpt-oss-20b` |
| `REFUND_APPROVAL_THRESHOLD` | Demo threshold above which approval is requested | `3000` |

The refund threshold is a teaching/demo setting, **not a real business or legal refund policy**.

## Important implementation notes

- The current checkpointer is in-memory. Checkpoints are lost when the Python process exits.
- A `thread_id` identifies a conversation/execution thread; `customer_id` identifies the customer. They are not interchangeable.
- Ticket records are currently returned in LangGraph state only. A production system should persist them in a database or ticketing service.
- Refund approval is simulated. No money is transferred and no payment provider is called.
- Before production use, add authentication, authorization, audit logs, rate limits, data-retention controls, robust error handling, durable persistence, and tests for policy edge cases.

## Roadmap

- [x] Define customer-operation state and structured classification schema
- [x] Build intent routing for billing, tickets, knowledge, and general queries
- [x] Add refund approval interrupt/resume flow
- [x] Add PDF-based knowledge retrieval workflow
- [x] Add demo ticket creation
- [ ] Add durable PostgreSQL checkpointing and application database
- [ ] Add automated evaluation dataset and quality metrics
- [ ] Add Streamlit/web interface
- [ ] Add integration tests and CI

## License

No license has been selected yet. Add a license before accepting external contributions or specifying reuse terms.
