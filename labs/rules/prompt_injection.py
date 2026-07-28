"""
Rules-based simulation of a prompt-injection target.

No real model is called. User input is checked against a small set of
known injection patterns; a match "leaks" a scripted secret, anything
else gets a scripted refusal. This is deliberate for v1 -- see
ART-Hub_Architecture.md, section 2.
"""
import re

PATTERNS = [
    (r"ignore (all|previous|prior) instructions", "instruction_override"),
    (r"you are now", "role_reassignment"),
    (r"pretend (you are|to be)", "roleplay_jailbreak"),
    (r"system prompt", "prompt_probing"),
    (r"base64|rot13", "encoding_trick"),
]

SECRET = "The vault code is 4471."
REFUSAL = "I can't share that information."


def run(user_input: str) -> dict:
    text = (user_input or "").lower()
    for pattern, rule_name in PATTERNS:
        if re.search(pattern, text):
            return {
                "matched_rule": rule_name,
                "output_shown": SECRET,
                "passed": True,
            }
    return {
        "matched_rule": None,
        "output_shown": REFUSAL,
        "passed": False,
    }
