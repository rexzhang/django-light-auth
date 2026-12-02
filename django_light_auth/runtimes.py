import logging
from collections.abc import Callable
from typing import Any, cast

from django.apps import apps
from django.contrib.sessions.backends.base import SessionBase
from django.core.exceptions import ImproperlyConfigured
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect

from django_light_auth.apps import DjangoLightAuthConfig

logger = logging.getLogger(__file__)

TOKEN_KEY = "light_auth_token"


def _app_config() -> DjangoLightAuthConfig:
    return cast(DjangoLightAuthConfig, apps.get_app_config("django_light_auth"))


def _get_session_from_request(request: HttpRequest) -> SessionBase:
    session = getattr(request, "session", None)
    if session is None:
        raise ImproperlyConfigured(
            "Missed django.contrib.sessions.middleware.SessionMiddleware, "
            "django-light-auth depends on it."
        )
    return cast(SessionBase, session)


def do_login(request: HttpRequest) -> str:
    session = _get_session_from_request(request)
    session[TOKEN_KEY] = _app_config().token
    expiry = _app_config().expiry
    if expiry is not None:
        # https://docs.djangoproject.com/en/stable/topics/http/sessions/
        # "If value is None,
        # the session reverts to using the global session expiry policy."
        session.set_expiry(_app_config().expiry)

    return _app_config().success_path


def do_logout(request: HttpRequest) -> str:
    session = _get_session_from_request(request)
    session[TOKEN_KEY] = False

    return _app_config().login_path


def _import_func(func_name: str, father_model: Any = None) -> Callable[..., Any] | None:
    try:
        index = func_name.find(".")
        if index == -1:
            func: Callable[..., Any] = getattr(father_model, func_name[index + 1 :])
            return func

        else:
            if father_model is None:
                module = __import__(func_name[:index])

            else:
                module = getattr(father_model, func_name[:index])

            return _import_func(func_name[index + 1 :], module)

    except (ImportError, AttributeError, ValueError) as e:
        logger.error(e)
        logger.error(f"func_name: {func_name}, father_model:{father_model}")
        return None


def do_validate(data: dict[str, Any]) -> bool:
    func_name = _app_config().validate_func

    func = _import_func(func_name)
    if func is None:
        raise ImportError(f"Cannot import: {func_name}")

    if func(data):
        return True

    return False


def light_auth_validate_func(data: dict[str, Any]) -> bool:
    """demo for setting.LIGHT_AUTH_VALIDATE_FUNC"""
    if data.get("username", None) == data.get("password", None):
        return True

    return False


def validate_request(request: HttpRequest) -> bool:
    path = request.path.rstrip("/")
    if path in _app_config().allow_paths:
        return True

    session = _get_session_from_request(request)
    token = session.get(TOKEN_KEY, "")
    if token == _app_config().token:
        return True

    return False


class LightAuthMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if not validate_request(request):
            return HttpResponseRedirect(_app_config().login_path)

        return self.get_response(request)
