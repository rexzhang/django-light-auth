from typing import Any, cast
from urllib.parse import urlencode

from asgiref.sync import sync_to_async
from django import forms
from django.contrib import messages
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import View

from django_light_auth.runtimes import ado_login, ado_logout, do_validate


class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)
    next = forms.CharField(required=False, widget=forms.HiddenInput)


class LoginView(View):
    template_name = "django_light_auth/login.html"
    form_class: type[LoginForm] = LoginForm
    initial: dict[str, Any] = {}

    def _safe_next(self, request: HttpRequest, next_url: str) -> str | None:
        if next_url and url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return next_url

        return None

    async def _render(self, request: HttpRequest, form: LoginForm) -> HttpResponse:
        return cast(
            HttpResponse,
            await sync_to_async(render)(request, self.template_name, {"form": form}),
        )

    async def get(
        self, request: HttpRequest, *args: Any, **kwargs: Any
    ) -> HttpResponse:
        initial = {**self.initial, "next": request.GET.get("next", "")}
        form = self.form_class(initial=initial)
        return await self._render(request, form)

    async def post(
        self, request: HttpRequest, *args: Any, **kwargs: Any
    ) -> HttpResponse:
        form = self.form_class(request.POST)
        if not await sync_to_async(form.is_valid)():
            return await self._render(request, form)

        if not await sync_to_async(do_validate)(form.cleaned_data):
            await sync_to_async(messages.add_message)(
                request,
                messages.ERROR,
                "Invalid username and/or password! Please try again.",
            )
            next_url = form.cleaned_data.get("next", "")
            query = urlencode({"next": next_url}) if next_url else ""
            target = f"{request.path}?{query}" if query else request.path
            return HttpResponseRedirect(target)

        fallback = await ado_login(request)
        next_target = self._safe_next(request, form.cleaned_data.get("next", ""))
        return HttpResponseRedirect(
            next_target if next_target is not None else fallback
        )


class LogoutView(View):
    async def get(
        self, request: HttpRequest, *args: Any, **kwargs: Any
    ) -> HttpResponse:
        return HttpResponseRedirect(await ado_logout(request))
