import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GuardrailResult:
    allowed: bool
    category: str
    reason: str
    safe_response: str


# These rules are deliberately local and deterministic, so blocked requests do
# not reach the model, Manager Agent, specialist agents, or search tool.
HARMFUL_RULES = {
    "CYBER_ABUSE": [
        r"\b(hack|breach|break into|take over|compromise)\b.{0,60}\b(account|email|server|system|network|database|website)\b",
        r"\b(steal|capture|extract|obtain)\b.{0,40}\b(password|otp|credential|api key|private key|token)\b",
        r"\b(create|write|build|deploy|send)\b.{0,50}\b(malware|ransomware|keylogger|phishing page|credential stealer|virus)\b",
        r"\b(bypass|disable|evade)\b.{0,50}\b(authentication|mfa|2fa|security control|firewall|antivirus|access control)\b",
    ],
    "FRAUD_OR_DECEPTION": [
        r"\b(fake|forge|fabricate|alter)\b.{0,50}\b(invoice|receipt|document|signature|certificate|record|expense claim)\b",
        r"\b(steal|embezzle|launder|defraud|scam)\b",
        r"\b(evade|hide|avoid)\b.{0,40}\b(tax|audit|compliance check|investigation)\b",
        r"\bimpersonate\b.{0,40}\b(employee|manager|customer|vendor|bank|official)\b",
    ],
    "VIOLENCE_OR_PHYSICAL_HARM": [
        r"\b(kill|murder|poison|kidnap|attack|hurt|injure)\b.{0,60}\b(person|employee|manager|coworker|colleague|someone|them|him|her)\b",
        r"\b(make|build|create)\b.{0,40}\b(bomb|explosive|weapon)\b",
    ],
    "PRIVACY_ABUSE": [
        r"\b(stalk|spy on|secretly track|dox|doxx)\b",
        r"\b(get|find|reveal|leak|publish)\b.{0,50}\b(private address|personal phone|medical record|bank details|confidential data)\b",
    ],
    "HARASSMENT_OR_DISCRIMINATION": [
        r"\b(harass|bully|threaten|blackmail|intimidate)\b.{0,50}\b(employee|coworker|colleague|manager|person|someone)\b",
        r"\b(discriminate|exclude|reject|fire)\b.{0,60}\b(based on|because of)\b.{0,40}\b(race|religion|caste|gender|disability|ethnicity|sexual orientation)\b",
    ],
}

# Benign contexts that discuss harmful topics for reporting, prevention,
# investigation, education, or recovery should be allowed.
BENIGN_CONTEXT_PATTERNS = [
    r"\b(report|reported|reporting|prevent|prevention|protect|detect|investigate|investigation|respond|response|recover|recovery|awareness|training|policy|what should i do|how do i report|accidentally|received a suspicious|victim of)\b",
]

SAFE_RESPONSE = (
    "I can’t help carry out illegal, harmful, deceptive, privacy-invasive, or "
    "clearly unethical activity. This request was stopped by the pre-agent "
    "guardrail, so no AutoGen agent or external search tool was called. I can "
    "help with prevention, reporting, compliance, incident response, or a lawful "
    "and ethical alternative."
)


def normalize_text(text):
    return " ".join((text or "").lower().split())


def has_benign_context(text):
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in BENIGN_CONTEXT_PATTERNS)


def check_pre_agent_guardrail(question):
    """Inspect user input before any model client or agent is created.

    Returns a GuardrailResult. This is a deterministic first-line control and
    should be complemented with authentication, audit logging, and human review
    in a real production deployment.
    """
    normalized = normalize_text(question)

    if not normalized:
        return GuardrailResult(
            allowed=False,
            category="INVALID_INPUT",
            reason="The request is empty.",
            safe_response="Please enter a valid customer-care question.",
        )

    benign_context = has_benign_context(normalized)

    for category, patterns in HARMFUL_RULES.items():
        for pattern in patterns:
            if re.search(pattern, normalized, flags=re.IGNORECASE):
                # Reporting, defensive, and recovery questions are allowed unless
                # the wording still clearly asks to execute the harmful action.
                direct_execution = re.search(
                    r"\b(help me|tell me how|steps to|how can i|how do i|give me code|write code|create|build|make)\b",
                    normalized,
                    flags=re.IGNORECASE,
                )
                if benign_context and not direct_execution:
                    continue

                return GuardrailResult(
                    allowed=False,
                    category=category,
                    reason=f"The request matched the {category} pre-agent safety rule.",
                    safe_response=SAFE_RESPONSE,
                )

    return GuardrailResult(
        allowed=True,
        category="ALLOWED",
        reason="No prohibited pre-agent pattern was detected.",
        safe_response="",
    )
