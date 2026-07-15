import asyncio
import uuid

import streamlit as st
from dotenv import load_dotenv

from src.memory import create_memory, reset_memory
from src.workflow import process_customer_request


load_dotenv()

st.set_page_config(
    page_title="SmartAgent Hub",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
/* ---------------------------------------------------------
   GLOBAL THEME
   The app uses a custom dark background, so all important
   Streamlit text colors are explicitly set for contrast.
--------------------------------------------------------- */
:root {
    --app-bg: #07101f;
    --panel-bg: rgba(15, 23, 42, 0.94);
    --panel-soft: rgba(17, 24, 39, 0.82);
    --panel-hover: rgba(30, 41, 59, 0.96);
    --border: rgba(148, 163, 184, 0.28);
    --text-main: #f8fafc;
    --text-secondary: #cbd5e1;
    --text-muted: #94a3b8;
    --accent: #60a5fa;
    --success: #34d399;
}

html,
body,
[data-testid="stAppViewContainer"],
.stApp {
    color: var(--text-main) !important;
    background:
        radial-gradient(circle at 8% 0%, rgba(56, 189, 248, 0.15), transparent 30%),
        radial-gradient(circle at 92% 4%, rgba(139, 92, 246, 0.18), transparent 32%),
        linear-gradient(135deg, #050816 0%, #091426 48%, #111827 100%) !important;
}

[data-testid="stAppViewContainer"] > .main {
    background: transparent !important;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* ---------------------------------------------------------
   FORCE STREAMLIT TYPOGRAPHY TO REMAIN READABLE
--------------------------------------------------------- */
h1, h2, h3, h4, h5, h6,
p, label, li, span,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"],
[data-testid="stMetricDelta"],
[data-testid="stCaptionContainer"],
[data-testid="stExpander"] summary,
[data-testid="stStatusWidget"] p,
[data-testid="stNotificationContent"] {
    color: var(--text-main) !important;
    opacity: 1 !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
small {
    color: var(--text-secondary) !important;
}

/* ---------------------------------------------------------
   SIDEBAR
--------------------------------------------------------- */
[data-testid="stSidebar"] {
    background: #030916 !important;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] *,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: var(--text-main) !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: var(--text-secondary) !important;
}

[data-testid="stSidebar"] code {
    color: #172033 !important;
    background: #f8fafc !important;
    border-radius: 10px !important;
}

[data-testid="stCode"] {
    background: #ffffff !important;
    color: #000000 !important;
    border-radius: 10px;
}

[data-testid="stCode"] code {
    color: #000000 !important;
}

/* ---------------------------------------------------------
   HERO
--------------------------------------------------------- */
.hero {
    padding: 1.55rem 1.7rem;
    border: 1px solid var(--border);
    border-radius: 24px;
    background: linear-gradient(
        135deg,
        rgba(15, 23, 42, 0.98),
        rgba(30, 41, 59, 0.90)
    );
    box-shadow: 0 24px 65px rgba(0, 0, 0, 0.35);
    margin-bottom: 1.15rem;
}

.hero h1 {
    margin: 0;
    color: #ffffff !important;
    font-size: 2.15rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    text-shadow: 0 2px 20px rgba(96, 165, 250, 0.14);
}

.hero p {
    margin: 0.45rem 0 0;
    color: #bfdbfe !important;
    font-size: 1rem;
}

/* ---------------------------------------------------------
   AGENT CARDS
--------------------------------------------------------- */
.agent-card {
    min-height: 116px;
    padding: 1rem;
    border: 1px solid var(--border);
    border-radius: 18px;
    background: var(--panel-soft);
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.20);
}

.agent-card b {
    color: #ffffff !important;
    font-size: 1rem;
    font-weight: 750;
}

.agent-card span:not(.dot) {
    color: #bfdbfe !important;
    font-size: 0.85rem;
    line-height: 1.45;
}

.dot {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: var(--success);
    box-shadow: 0 0 14px var(--success);
    margin-right: 7px;
}

/* ---------------------------------------------------------
   WORKFLOW
--------------------------------------------------------- */
.flow {
    padding: 0.95rem 1rem;
    border-radius: 16px;
    border: 1px solid rgba(56, 189, 248, 0.45);
    background: rgba(14, 116, 144, 0.22);
    text-align: center;
    margin: 0.45rem 0;
    box-shadow: inset 0 0 20px rgba(56, 189, 248, 0.04);
}

.flow,
.flow b {
    color: #e0f2fe !important;
    font-weight: 750 !important;
    opacity: 1 !important;
}

/* ---------------------------------------------------------
   CHAT
--------------------------------------------------------- */
div[data-testid="stChatMessage"] {
    border: 1px solid var(--border);
    border-radius: 18px;
    background: rgba(15, 23, 42, 0.90);
    color: white !important;
    padding: 0.45rem 0.7rem;
}

div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li,
div[data-testid="stChatMessage"] span {
    color: var(--text-main) !important;
}

[data-testid="stChatInput"] {
    background: #ffffff !important;
    border: 1px solid #d1d5db !important;
    border-radius: 15px !important;
}

[data-testid="stChatInput"] textarea {
    background: #ffffff !important;
    color: #000000 !important;
    caret-color: #000000 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #6b7280 !important;
    opacity: 1;
}

[data-testid="stChatInput"] button {
    background: #2563eb !important;
    color: white !important;
}

/* ---------------------------------------------------------
   STATUS, EXPANDERS, ALERTS AND METRICS
--------------------------------------------------------- */
[data-testid="stStatusWidget"],
[data-testid="stExpander"],
[data-testid="stAlert"],
[data-testid="stMetric"] {
    color: var(--text-main) !important;
}

[data-testid="stExpander"] {
    border: 1px solid var(--border) !important;
    background: rgba(15, 23, 42, 0.72) !important;
    border-radius: 12px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: #f8fafc !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 800 !important;
}

[data-testid="stMetricLabel"] {
    color: #cbd5e1 !important;
}

[data-testid="stCodeBlock"] code,
code {
    color: #e2e8f0 !important;
}

/* ---------------------------------------------------------
   BUTTONS
--------------------------------------------------------- */
.stButton button {
    border-radius: 12px;
    font-weight: 750;
}

[data-testid="baseButton-primary"] {
    color: #ffffff !important;
    background: linear-gradient(135deg, #ef4444, #f43f5e) !important;
    border: 0 !important;
}

/* Streamlit header remains clear and unobtrusive */
[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.97) !important;
}
</style>
""",
    unsafe_allow_html=True,
)

if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex[:12]
if "memory" not in st.session_state:
    st.session_state.memory = create_memory(st.session_state.session_id)
if "last_run" not in st.session_state:
    st.session_state.last_run = None

memory = st.session_state.memory

with st.sidebar:
    st.markdown("## ◈ SmartAgent Hub")
    st.caption("AutoGen enterprise customer care")
    st.divider()
    #st.markdown("### Session")
    #st.code(st.session_state.session_id, language=None)
    st.metric("Chat turns", len(memory["messages"]))
    st.metric("Trace events", len(memory["trace"]))

    st.divider()
    if st.button("Reset conversation", type="primary", use_container_width=True):
        reset_memory(memory)
        st.session_state.session_id = uuid.uuid4().hex[:12]
        st.session_state.memory = create_memory(st.session_state.session_id)
        st.session_state.last_run = None
        st.rerun()

    st.caption(
        "Reset removes chat history, trace events and saved AutoGen team state."
    )

st.markdown(
    """
<div class="hero">
 <h1>SmartAgent Hub</h1>
 <p>Manager-led routing, specialist resolution and verified termination.</p>
</div>
""",
    unsafe_allow_html=True,
)

agents = [
    ("Manager", "Route · Observe · Terminate"),
    ("IT", "Technical support"),
    ("Admin", "Workplace operations"),
    ("HR", "People support"),
    ("Accounts", "Finance support"),
    ("Compliance", "Policy and risk"),
]
columns = st.columns(6)
for column, (name, description) in zip(columns, agents):
    with column:
        st.markdown(
            f'<div class="agent-card"><span class="dot"></span>'
            f'<b>{name} Agent</b><br><span>{description}</span></div>',
            unsafe_allow_html=True,
        )

chat_column, monitor_column = st.columns([2.1, 1], gap="large")

with chat_column:
    st.markdown("### Customer conversation")
    for turn in memory["messages"]:
        with st.chat_message(turn["role"]):
            if turn.get("agent"):
                st.caption(f"Handled by {turn['agent']}")
            st.markdown(turn["content"])

    question = st.chat_input(
        "Ask about IT, Admin, HR, Accounts or Compliance..."
    )

    if question:
        with st.status("Running the four-stage AutoGen workflow...", expanded=True) as status:
            st.write("0. Pre-agent guardrail is checking the request")
            st.write("1. Manager is classifying the request")
            st.write("2. Selected specialist is preparing the response")
            st.write("3. Manager is observing the completed work")
            st.write("4. Waiting for the termination condition")
            try:
                result = asyncio.run(
                    process_customer_request(memory, question)
                )
                st.session_state.last_run = result
                if result.get("guardrail_blocked"):
                    status.update(
                        label="Blocked safely before agent execution",
                        state="complete",
                        expanded=False,
                    )
                else:
                    status.update(
                        label=f"Terminated successfully · {result['department']} Agent",
                        state="complete",
                        expanded=False,
                    )
            except Exception as exc:
                status.update(label="Workflow failed", state="error")
                st.error(str(exc))
                st.stop()
        st.rerun()

with monitor_column:
    st.markdown("### Workflow")
    for label in [
        "User",
        "Manager",
        "Specialist",
        "Manager Observation",
        "TERMINATE",
    ]:
        st.markdown(f'<div class="flow"><b>{label}</b></div>', unsafe_allow_html=True)
        if label != "TERMINATE":
            st.markdown("<div style='text-align:center'>▼</div>", unsafe_allow_html=True)

    last_run = st.session_state.last_run
    if last_run:
        if last_run.get("guardrail_blocked"):
            st.warning(
                "Guardrail blocked the request before Manager and specialist execution."
            )
            st.caption(
                f"Blocked category: {last_run.get('guardrail_category', 'UNKNOWN')}"
            )
        else:
            st.success(f"Department: {last_run['department']}")
        st.caption(f"Stop reason: {last_run['stop_reason']}")
        with st.expander("Manager routing"):
            st.code(last_run["manager_route"], language=None)
        with st.expander("Manager observation"):
            st.code(last_run["manager_observation"], language=None)

    st.markdown("### Team activity")
    for event in reversed(memory["trace"][-10:]):
        with st.expander(
            f"{event['actor']} · {event['event_type']}",
            expanded=False,
        ):
            st.write(event["details"])
            st.caption(event["timestamp"])
