from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Module
from labs.models import Submission


@login_required
def dashboard(request):
    modules = list(Module.objects.all())
    passed_module_ids = set(
        Submission.objects.filter(user=request.user, passed=True).values_list(
            "module_id", flat=True
        )
    )
    for m in modules:
        m.completed = m.id in passed_module_ids
    return render(request, "dashboard.html", {"modules": modules})
