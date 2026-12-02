from importlib import import_module

from django.apps import apps
from django.conf import settings
from django.test import SimpleTestCase, override_settings

from django_light_auth.runtimes import TOKEN_KEY
from tests.views import flag


@override_settings(ROOT_URLCONF="tests.urls")
class LightAuthMiddlewareTests(SimpleTestCase):
    def setUp(self) -> None:
        flag.clear()

    def _login(self) -> None:
        store = import_module(settings.SESSION_ENGINE).SessionStore()
        store[TOKEN_KEY] = apps.get_app_config("django_light_auth").token
        store.save()
        self.client.cookies[settings.SESSION_COOKIE_NAME] = store.session_key

    def test_anonymous_request_skips_view(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/login")
        self.assertEqual(flag, [])

    def test_authenticated_request_executes_view(self) -> None:
        self._login()
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(flag, ["/"])

    def test_login_path_open_for_anonymous(self) -> None:
        response = self.client.get("/login/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(flag, [])

    def test_logout_path_executes_and_redirects_to_login(self) -> None:
        response = self.client.get("/logout/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/login")
        self.assertEqual(flag, [])

    def test_invalid_session_cookie_skips_view(self) -> None:
        self.client.cookies[settings.SESSION_COOKIE_NAME] = "invalid-or-expired"
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(flag, [])
