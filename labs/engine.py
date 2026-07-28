"""
The one seam in the whole app.

Every view, admin action, or report talks to run_lab() and nothing
else. Today it dispatches to two rules engines (regex matcher,
threshold lookup). If v2 ever needs real execution, only the
internals of this file change -- see ART-Hub_Architecture.md, section 3.
"""
from modules.models import Module
from .rules import prompt_injection, adversarial_ml

ENGINES = {
    Module.Type.INJECTION: prompt_injection.run,
    Module.Type.ADVERSARIAL_ML: adversarial_ml.run,
}


def run_lab(module: Module, user_input) -> dict:
    engine = ENGINES.get(module.type)
    if engine is None:
        raise ValueError(f"No lab engine registered for module type '{module.type}'")
    return engine(user_input)
