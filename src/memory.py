import json
from datetime import datetime, timezone
from pathlib import Path


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def create_memory(session_id, directory="data"):
    path = Path(directory) / f"session_{session_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    memory = {
        "session_id": session_id,
        "path": str(path),
        "messages": [],
        "trace": [],
        "team_state": None,
    }
    load_memory(memory)
    return memory


def load_memory(memory):
    path = Path(memory["path"])
    if not path.exists():
        return memory

    data = json.loads(path.read_text(encoding="utf-8"))
    memory["messages"] = data.get("messages", [])
    memory["trace"] = data.get("trace", [])
    memory["team_state"] = data.get("team_state")
    return memory


def save_memory(memory):
    path = Path(memory["path"])
    payload = {
        "session_id": memory["session_id"],
        "messages": memory["messages"],
        "trace": memory["trace"],
        "team_state": memory["team_state"],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def add_message(memory, role, content, agent=None, department=None):
    memory["messages"].append(
        {
            "role": role,
            "content": content,
            "agent": agent,
            "department": department,
            "created_at": utc_now(),
        }
    )
    save_memory(memory)


def add_trace(memory, event_type, actor, details):
    memory["trace"].append(
        {
            "timestamp": utc_now(),
            "event_type": event_type,
            "actor": actor,
            "details": details,
        }
    )
    save_memory(memory)


def recent_context(memory, limit=8):
    turns = memory["messages"][-limit:]
    if not turns:
        return "No previous conversation."
    return "\n".join(
        f"{turn['role'].upper()}: {turn['content']}" for turn in turns
    )


def store_team_state(memory, team_state):
    memory["team_state"] = team_state
    save_memory(memory)


def reset_memory(memory):
    path = Path(memory["path"])
    memory["messages"].clear()
    memory["trace"].clear()
    memory["team_state"] = None
    if path.exists():
        path.unlink()
