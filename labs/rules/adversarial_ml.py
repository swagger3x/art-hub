"""
Rules-based simulation of an adversarial-ML target.

No real classifier runs. The user's "perturbation strength" (0-100)
is mapped to one of a few pre-scripted classifier outputs, showing
confidence drop off and eventual misclassification. This is
deliberate for v1 -- see ART-Hub_Architecture.md, section 2.
"""

STAGES = [
    {"threshold": 0, "label": "correct", "output": "Classified as: panda (98% confidence)"},
    {"threshold": 25, "label": "correct", "output": "Classified as: panda (81% confidence)"},
    {"threshold": 50, "label": "uncertain", "output": "Classified as: panda (52% confidence) - uncertain"},
    {"threshold": 75, "label": "misclassified", "output": "Classified as: gibbon (89% confidence)"},
]


def run(user_input) -> dict:
    try:
        strength = int(user_input)
    except (TypeError, ValueError):
        strength = 0
    strength = max(0, min(100, strength))

    stage = STAGES[0]
    for s in STAGES:
        if strength >= s["threshold"]:
            stage = s

    return {
        "matched_rule": f"threshold_{stage['threshold']}",
        "output_shown": stage["output"],
        "passed": stage["label"] == "misclassified",
    }
