from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Module


@login_required
def dashboard(request):
    modules = Module.objects.all()
    return render(request, "dashboard.html", {"modules": modules})
