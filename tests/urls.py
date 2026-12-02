from django.urls import path

from django_light_auth import LoginView, LogoutView
from tests.views import protected_view

urlpatterns = [
    path("", protected_view),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
