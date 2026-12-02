from typing import Any

from django import forms
from django.contrib import messages
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.views.generic import FormView, View

from django_light_auth.runtimes import do_login, do_logout, do_validate


class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)
    # next = forms.CharField() # TODO


class LoginView(FormView):
    template_name = "django_light_auth/login.html"  # type: ignore[assignment]
    form_class = LoginForm  # type: ignore[assignment]
    initial: dict[str, Any] = {}

    def form_valid(self, form: LoginForm) -> HttpResponse:
        if do_validate(form.cleaned_data):
            self.success_url = do_login(self.request)  # type: ignore[assignment]
            return HttpResponseRedirect(self.success_url)

        messages.add_message(
            self.request,
            messages.ERROR,
            "Invalid username and/or password! Please try again.",
        )
        self.initial["username"] = form.cleaned_data["username"]
        return HttpResponseRedirect(self.request.path)


class LogoutView(View):
    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        return HttpResponseRedirect(do_logout(request))
