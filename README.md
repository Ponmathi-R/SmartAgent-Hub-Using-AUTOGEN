# SMART AGENT HUB — Functional AutoGen Multi-Agent Customer Care

This version uses functions for all project-defined creation, orchestration,
memory, state and routing logic. It defines no custom application classes.

AutoGen's own `AssistantAgent`, `SelectorGroupChat` and model client are library
classes and are instantiated inside factory functions.

## Exact workflow

```text
User
  ↓
Manager
  ↓
Exactly one Specialist
  ↓
Manager Observation
  ↓
TERMINATE
```

The selector function makes this order deterministic:

1. A user message always selects `manager_agent`.
2. The manager returns `ROUTE: <DEPARTMENT>`.
3. The selector parses that route and selects exactly one specialist.
4. Every specialist response returns control to `manager_agent`.
5. The manager observes the answer and outputs `TERMINATE`.
6. `TextMentionTermination("TERMINATE")` ends the run.

Safety guards also stop the run after five total messages or 120 seconds.

## Six agents

- Manager Agent
- IT Agent
- Admin Agent
- HR Agent
- Accounts Agent
- Compliance Agent

## Installation

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Update `.env`:

```env
OPENAI_API_KEY=your_key
MODEL_NAME=gpt-4.1-mini
ENABLE_WEB_SEARCH=true
```

Run:

```powershell
streamlit run app.py
```

## Files

```text
app.py
src/
  agents.py
  memory.py
  prompts.py
  team.py
  tools.py
  workflow.py
data/
.env.example
requirements.txt
```

## State and memory

- Streamlit keeps the active session dictionary in `st.session_state`.
- Chat, trace and AutoGen team state are persisted to a session JSON file.
- `team.save_state()` captures the team and agent state after each completed run.
- Reset removes the session JSON, chat, trace and stored team state.
- Each new customer question runs a fresh four-stage workflow while recent
  customer-facing chat is injected as context.

## Production safeguards to add

- Company authentication and role-based access
- Approved internal knowledge sources
- PII and secret redaction before model calls
- Human approval for legal, disciplinary and payment decisions
- Durable audit database
- Prompt-injection and tool-output validation
- Rate limiting, retries, monitoring and model fallback

## Pre-agent guardrail

`src/guardrails.py` checks each user request before the model client, Manager Agent,
specialist agents, or search tool are created. Requests that clearly ask for illegal,
harmful, deceptive, privacy-invasive, discriminatory, or unethical actions are blocked
locally and return `PRE_AGENT_GUARDRAIL_TERMINATION`.

Defensive, reporting, incident-response, prevention, and recovery questions are allowed.
The guardrail is deterministic and does not consume LLM tokens.


## Dashboard text visibility fix

This version includes:

- A forced dark Streamlit theme in `.streamlit/config.toml`
- Explicit white and light-blue text colors
- High-contrast sidebar labels and metrics
- High-contrast agent cards and workflow boxes
- Dark chat input with white typed text
- Visible placeholder, expander, status and trace text

After replacing the project, stop the existing Streamlit process and restart it.
A browser hard refresh may also be required: `Ctrl + Shift + R`.
