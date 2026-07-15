from .agents import create_all_agents, create_model_client
from .guardrails import check_pre_agent_guardrail
from .memory import (
    add_message,
    add_trace,
    recent_context,
    store_team_state,
)
from .team import extract_route, create_team


def message_content(message):
    content = getattr(message, "content", "")
    return content if isinstance(content, str) else str(content)


def find_message(messages, source):
    for message in reversed(messages):
        if getattr(message, "source", "") == source:
            return message_content(message)
    return ""


def find_specialist_message(messages):
    specialist_names = {
        "it_agent": "IT",
        "admin_agent": "ADMIN",
        "hr_agent": "HR",
        "accounts_agent": "ACCOUNTS",
        "compliance_agent": "COMPLIANCE",
    }
    for message in reversed(messages):
        source = getattr(message, "source", "")
        if source in specialist_names:
            return {
                "agent": source,
                "department": specialist_names[source],
                "content": message_content(message),
            }
    return None


async def process_customer_request(memory, question):
    # Run the deterministic guardrail before creating the model client. A blocked
    # request therefore never reaches the Manager, specialists, model provider,
    # search tool, or any other AutoGen component.
    guardrail = check_pre_agent_guardrail(question)

    add_message(memory, "user", question)
    add_trace(memory, "guardrail_check", "Pre-Agent Guardrail", guardrail.reason)

    if not guardrail.allowed:
        add_trace(
            memory,
            "guardrail_blocked",
            "Pre-Agent Guardrail",
            f"Category: {guardrail.category}. Workflow terminated before agent execution.",
        )
        add_message(
            memory,
            "assistant",
            guardrail.safe_response,
            agent="Pre-Agent Guardrail",
            department="BLOCKED",
        )
        return {
            "answer": guardrail.safe_response,
            "department": "BLOCKED",
            "manager_route": "Not called",
            "manager_observation": "Not called",
            "stop_reason": "PRE_AGENT_GUARDRAIL_TERMINATION",
            "message_count": 0,
            "guardrail_blocked": True,
            "guardrail_category": guardrail.category,
        }

    add_trace(memory, "request_received", "User", question)
    model_client = create_model_client()

    try:
        manager, specialists, participants = create_all_agents(model_client)
        team = create_team(participants, model_client)

        context = recent_context(memory)
        task = f"""
Previous customer-care conversation:
{context}

CURRENT CUSTOMER REQUEST:
{question}

Follow this sequence exactly:
1. The manager routes the request.
2. Exactly one specialist answers.
3. The manager observes the completed response.
4. The manager emits the configured completion keyword.
""".strip()

        result = await team.run(task=task)

        manager_first = ""
        manager_last = ""
        for message in result.messages:
            if getattr(message, "source", "") == "manager_agent":
                text = message_content(message)
                if not manager_first:
                    manager_first = text
                manager_last = text

        department = extract_route(manager_first) or "UNKNOWN"
        specialist = find_specialist_message(result.messages)

        if not specialist:
            raise RuntimeError(
                "The workflow ended without a specialist response. "
                f"Stop reason: {result.stop_reason}"
            )

        add_trace(memory, "routing_decision", "Manager Agent", manager_first)
        add_trace(
            memory,
            "specialist_response",
            specialist["agent"],
            "Specialist completed the customer response.",
        )
        add_trace(memory, "manager_observation", "Manager Agent", manager_last)
        add_trace(
            memory,
            "termination",
            "AutoGen Team",
            result.stop_reason or "Completion keyword detected.",
        )

        add_message(
            memory,
            "assistant",
            specialist["content"],
            agent=specialist["agent"],
            department=specialist["department"],
        )

        team_state = await team.save_state()
        store_team_state(memory, team_state)

        return {
            "answer": specialist["content"],
            "department": specialist["department"],
            "manager_route": manager_first,
            "manager_observation": manager_last,
            "stop_reason": result.stop_reason,
            "message_count": len(result.messages),
            "guardrail_blocked": False,
            "guardrail_category": "ALLOWED",
        }
    finally:
        await model_client.close()
