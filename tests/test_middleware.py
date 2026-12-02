from importlib import import_module
from typing import Any
from urllib.parse import urlencode

from django.apps import apps
from django.conf import settings
from django.test import SimpleTestCase, override_settings

from django_light_auth.apps import DjangoLightAuthConfig
from django_light_auth.runtimes import TOKEN_KEY
from tests.views import flag

LOGIN_PATH_MOUNTED = "/login/"
LOGOUT_PATH_MOUNTED = "/logout/"
TARGET_PATH = "/target"
UNSAFE_NEXT_URL = "https://evil.example.com/x"


@override_settings(ROOT_URLCONF="tests.urls")
class LightAuthMiddlewareTests(SimpleTestCase):
    def setUp(self) -> None:
        flag.clear()

    def _token(self) -> str:
        return apps.get_app_config("django_light_auth").token

    def _login(self, client: Any) -> None:
        store = import_module(settings.SESSION_ENGINE).SessionStore()
        store[TOKEN_KEY] = self._token()
        store.save()
        client.cookies[settings.SESSION_COOKIE_NAME] = store.session_key

    def test_anonymous_request_skips_view(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], DjangoLightAuthConfig.login_path)
        self.assertEqual(flag, [])

    def test_authenticated_request_executes_view(self) -> None:
        self._login(self.client)
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(flag, ["/"])

    def test_login_path_open_for_anonymous(self) -> None:
        response = self.client.get(LOGIN_PATH_MOUNTED)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(flag, [])

    def test_logout_path_executes_and_redirects_to_login(self) -> None:
        response = self.client.get(LOGOUT_PATH_MOUNTED)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], DjangoLightAuthConfig.login_path)
        self.assertEqual(flag, [])

    def test_invalid_session_cookie_skips_view(self) -> None:
        self.client.cookies[settings.SESSION_COOKIE_NAME] = "invalid-or-expired"
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(flag, [])

    async def test_anonymous_async_request_skips_view(self) -> None:
        response = await self.async_client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], DjangoLightAuthConfig.login_path)
        self.assertEqual(flag, [])

    async def test_authenticated_async_request_executes_view(self) -> None:
        self._login(self.async_client)
        response = await self.async_client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(flag, ["/"])


@override_settings(ROOT_URLCONF="tests.urls")
class LoginViewTests(SimpleTestCase):
    def setUp(self) -> None:
        flag.clear()

    def test_login_get_preserves_next_in_form(self) -> None:
        response = self.client.get(LOGIN_PATH_MOUNTED, {"next": TARGET_PATH})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].initial["next"], TARGET_PATH)

    def test_login_success_redirects_to_safe_next(self) -> None:
        response = self.client.post(
            LOGIN_PATH_MOUNTED, {"username": "u", "password": "u", "next": TARGET_PATH}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], TARGET_PATH)
        store = import_module(settings.SESSION_ENGINE).SessionStore(
            self.client.cookies[settings.SESSION_COOKIE_NAME].value
        )
        self.assertIsNotNone(store.get(TOKEN_KEY))

    def test_login_success_rejects_unsafe_next(self) -> None:
        response = self.client.post(
            LOGIN_PATH_MOUNTED,
            {"username": "u", "password": "u", "next": UNSAFE_NEXT_URL},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], DjangoLightAuthConfig.success_path)

    def test_login_failure_keeps_next_in_redirect(self) -> None:
        response = self.client.post(
            LOGIN_PATH_MOUNTED, {"username": "u", "password": "x", "next": TARGET_PATH}
        )
        self.assertEqual(response.status_code, 302)
        expected = f"{LOGIN_PATH_MOUNTED}?{urlencode({"next": TARGET_PATH})}"
        self.assertEqual(response["Location"], expected)

    def test_logout_flushes_session(self) -> None:
        store = import_module(settings.SESSION_ENGINE).SessionStore()
        store[TOKEN_KEY] = apps.get_app_config("django_light_auth").token
        store["other-key"] = "value"
        store.save()
        self.client.cookies[settings.SESSION_COOKIE_NAME] = store.session_key

        response = self.client.get(LOGOUT_PATH_MOUNTED)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], DjangoLightAuthConfig.login_path)
        self.assertEqual(flag, [])
        flushed = import_module(settings.SESSION_ENGINE).SessionStore(
            self.client.cookies[settings.SESSION_COOKIE_NAME].value
        )
        self.assertEqual(dict(flushed), {})
