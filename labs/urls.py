from django.urls import path
from .views import lab_detail

urlpatterns = [
    path("<slug:slug>/", lab_detail, name="lab_detail"),
]
