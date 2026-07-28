from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from modules.models import Module
from .engine import run_lab
from .models import Submission

TEMPLATE_MAP = {
    Module.Type.AWARENESS: "labs/awareness.html",
    Module.Type.INJECTION: "labs/injection.html",
    Module.Type.ADVERSARIAL_ML: "labs/adversarial_ml.html",
}


@login_required
def lab_detail(request, slug):
    module = get_object_or_404(Module, slug=slug)
    result = None

    if request.method == "POST":
        raw_input = request.POST.get("user_input", "")

        if module.type == Module.Type.AWARENESS:
            result = {
                "matched_rule": None,
                "output_shown": "Marked as read.",
                "passed": True,
            }
        else:
            result = run_lab(module, raw_input)

        Submission.objects.create(
            user=request.user,
            module=module,
            input_data=raw_input,
            matched_rule=result["matched_rule"],
            output_shown=result["output_shown"],
            passed=result["passed"],
        )

        if request.headers.get("HX-Request"):
            return render(request, "labs/_result.html", {"result": result})

    return render(
        request, TEMPLATE_MAP[module.type], {"module": module, "result": result}
    )
