import re

from autogen_agentchat.conditions import (
    MaxMessageTermination,
    TextMentionTermination,
    TimeoutTermination,
)
from autogen_agentchat.teams import SelectorGroupChat


ROUTE_TO_AGENT = {
    "IT": "it_agent",
    "ADMIN": "admin_agent",
    "HR": "hr_agent",
    "ACCOUNTS": "accounts_agent",
    "COMPLIANCE": "compliance_agent",
}


def extract_text(message):
    content = getattr(message, "content", "")
    return content if isinstance(content, str) else str(content)


def extract_route(text):
    match = re.search(
        r"ROUTE\s*:\s*(IT|ADMIN|HR|ACCOUNTS|COMPLIANCE)",
        text,
        flags=re.IGNORECASE,
    )
    return match.group(1).upper() if match else None


def create_selector_function():
    """Enforce: User -> Manager -> Specialist -> Manager -> TERMINATE."""

    def selector(messages):
        if not messages:
            return "manager_agent"

        last_message = messages[-1]
        last_source = getattr(last_message, "source", "")
        last_text = extract_text(last_message)

        # The user always hands control to the manager.
        if last_source == "user":
            return "manager_agent"

        # Manager's first response must contain a route.
        if last_source == "manager_agent":
            route = extract_route(last_text)
            if route:
                return ROUTE_TO_AGENT[route]

            # The manager's second response contains TERMINATE. The termination
            # condition normally stops before another selection is requested.
            if "TERMINATE" in last_text.upper():
                return None

            # Safe fallback: let the model-based selector retry selection.
            return None

        # Any specialist response returns to the manager for observation.
        if last_source in ROUTE_TO_AGENT.values():
            return "manager_agent"

        return "manager_agent"

    return selector


def create_termination_condition():
    text_stop = TextMentionTermination("TERMINATE")
    message_guard = MaxMessageTermination(max_messages=5)
    timeout_guard = TimeoutTermination(timeout_seconds=120)
    return text_stop | message_guard | timeout_guard


def create_team(participants, model_client):
    return SelectorGroupChat(
        participants=participants,
        model_client=model_client,
        selector_func=create_selector_function(),
        termination_condition=create_termination_condition(),
        allow_repeated_speaker=False,
    )
