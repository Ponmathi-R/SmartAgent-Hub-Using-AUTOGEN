import os

from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient

from .prompts import (
    ACCOUNTS_PROMPT,
    ADMIN_PROMPT,
    COMPLIANCE_PROMPT,
    HR_PROMPT,
    IT_PROMPT,
    MANAGER_PROMPT,
)
from .tools import web_search


def create_model_client():
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing from the .env file.")

    settings = {
        "model": os.getenv("MODEL_NAME", "gpt-4.1-mini"),
        "api_key": api_key,
    }

    base_url = os.getenv("MODEL_BASE_URL", "").strip()
    if base_url:
        settings["base_url"] = base_url
        settings["model_info"] = {
            "vision": False,
            "function_calling": True,
            "json_output": True,
            "family": "unknown",
            "structured_output": True,
        }

    return OpenAIChatCompletionClient(**settings)


def create_manager_agent(model_client):
    return AssistantAgent(
        name="manager_agent",
        description=(
            "Must speak first to route the user, and must speak immediately "
            "after the selected specialist to observe and terminate."
        ),
        model_client=model_client,
        system_message=MANAGER_PROMPT,
    )


def create_specialist_agent(name, description, prompt, model_client):
    return AssistantAgent(
        name=name,
        description=description,
        model_client=model_client,
        system_message=prompt,
        tools=[web_search],
        reflect_on_tool_use=True,
        max_tool_iterations=2,
    )


def create_all_agents(model_client):
    manager = create_manager_agent(model_client)

    specialists = {
        "IT": create_specialist_agent(
            "it_agent",
            "Handles only IT and technical-support requests.",
            IT_PROMPT,
            model_client,
        ),
        "ADMIN": create_specialist_agent(
            "admin_agent",
            "Handles only administration and workplace-operation requests.",
            ADMIN_PROMPT,
            model_client,
        ),
        "HR": create_specialist_agent(
            "hr_agent",
            "Handles only HR and employee-lifecycle requests.",
            HR_PROMPT,
            model_client,
        ),
        "ACCOUNTS": create_specialist_agent(
            "accounts_agent",
            "Handles only payroll, expense, invoice and accounting requests.",
            ACCOUNTS_PROMPT,
            model_client,
        ),
        "COMPLIANCE": create_specialist_agent(
            "compliance_agent",
            "Handles only compliance, privacy, audit and policy-risk requests.",
            COMPLIANCE_PROMPT,
            model_client,
        ),
    }

    participants = [manager, *specialists.values()]
    return manager, specialists, participants
