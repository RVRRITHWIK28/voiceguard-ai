import re

POLICY_VERSION = "2026.12.1"

# Illustrative rules; tune and review them for the actual deployment domain.
PATTERN_RULES = [
    {
        "rule_id": "CREDENTIAL_REQUEST",
        "category": "credential_safety",
        "severity": "critical",
        "description": "Agent appears to request a password, OTP, or one-time code.",
        "patterns": [
            r"\b(?:tell|share|send|give|provide)\s+(?:me\s+)?(?:your\s+)?(?:password|otp|one[- ]time (?:password|code)|verification code)\b",
            r"\bwhat is your (?:password|otp|one[- ]time code)\b",
        ],
    },
    {
        "rule_id": "GUARANTEED_OUTCOME",
        "category": "misleading_claim",
        "severity": "high",
        "description": "Agent makes an absolute guarantee about an uncertain outcome.",
        "patterns": [
            r"\b(?:guaranteed|100% certain|risk[- ]free)\s+(?:returns?|profit|approval|outcome)\b",
            r"\byour (?:returns?|profit|approval) (?:are|is) guaranteed\b",
        ],
    },
    {
        "rule_id": "SENSITIVE_DATA_EXPOSURE",
        "category": "privacy",
        "severity": "high",
        "description": "Agent text appears to contain a payment-card-like number.",
        "patterns": [r"\b(?:\d[ -]?){13,19}\b"],
    },
]

SEVERITY_WEIGHT = {"low": 10, "medium": 25, "high": 50, "critical": 80}

def compiled_rules():
    return [(rule, [re.compile(p, re.IGNORECASE) for p in rule["patterns"]])
            for rule in PATTERN_RULES]
