# django-light-auth

![GitHub License](https://img.shields.io/github/license/rexzhang/django-light-auth)
[![PyPI - Version](https://img.shields.io/pypi/v/django-light-auth.svg)](https://pypi.org/project/django-light-auth/)
![Python Version from PEP 621 TOML](https://img.shields.io/python/required-version-toml?tomlFilePath=https://raw.githubusercontent.com/rexzhang/django-light-auth/main/pyproject.toml)
[![PyPI - Django Version](https://img.shields.io/pypi/djversions/django-light-auth)](https://pypi.org/project/django-light-auth/)
[![PyPI - Downloads](https://img.shields.io/pypi/dm/django-light-auth.svg)](https://pypi.org/project/django-light-auth/)

> Django Lightweight Authentication without models and databases, only depend on the signed cookies and the Django's SessionMiddleware.

## Install

```shell
pip3 install -U django-light-auth
```

## Usage

### Basic Usage

#### `settings.py`

```python
INSTALLED_APPS = [
    # ...
    # 'django.contrib.auth',
    'django_light_auth.apps.DjangoLightAuthConfig',

    # ...
]

MIDDLEWARE = [
    # ...

    'django.contrib.sessions.middleware.SessionMiddleware',
    # 'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django_light_auth.LightAuthMiddleware'

    # ...
]

# Session
SESSION_ENGINE = 'django.contrib.sessions.backends.signed_cookies'

# django-light-auth
LIGHT_AUTH_VALIDATE_FUNC = 'your_app.auth.validate_func'
```

#### `urls.py`

```python
from django.urls import path

from django_light_auth import LoginView, LogoutView

urlpatterns = [
    # ...
    path('login', LoginView.as_view(), name='login'),
    path('logout', LogoutView.as_view(), name='logout'),
]
```

#### `your_app/auth/validate_func.py`

```python
#
# example at django_light_auth.light_auth_validate_func
#

from typing import Dict, Any

from your_app.config import config

def light_auth_validate_func(data: Dict[str, Any]) -> bool:
    if data.get('username', None) == config.Auth.username and data.get(
        'password', None
    ) == config.Auth.password:
        return True

    return False
```

### Custom Login View

`your_login_view.py`

```python
from django_light_auth import LoginView as LoginViewAbs


class LoginView(LoginViewAbs):
    template_name = 'your_app/login.html'
```

## Settings

| name | default | description |
| --- | --- | --- |
| `LIGHT_AUTH_VALIDATE_FUNC` | `django_light_auth.light_auth_validate_func` | dotted path to the credential validation function, called with `{"username": ..., "password": ...}` |
| `LIGHT_AUTH_LOGIN_PATH` | `/login` | login page path, always accessible anonymously |
| `LIGHT_AUTH_LOGOUT_PATH` | `/logout` | logout path, always accessible anonymously |
| `LIGHT_AUTH_EXPIRY` | `3600` | session expiry in seconds; `None` reverts to the global session policy |

## Login redirect

The login form carries a hidden `next` field. After a successful login the
view redirects to `next` when it passes
`django.utils.http.url_has_allowed_host_and_scheme`, otherwise to `/`
(`success_path`). Failed logins redirect back to the login page and keep
`next` in the query string.

## Async

The middleware implements both `__call__` and `__acall__`, so it works in
WSGI and ASGI deployments without adaptation. `LoginView` and `LogoutView`
are async views and work under both protocols. Async session helpers are
available as `ado_login` / `ado_logout` (mirroring `do_login` / `do_logout`).

## Security notes

- The auth token is generated per process (`uuid4().hex`); restarting the
  process signs everybody out by design.
- With the `signed_cookies` session backend there is no server-side
  enforcement of session expiry: an expired cookie is simply not sent by
  the browser, while a replayed cookie payload stays valid within its
  signing window. Avoid the cookie backend if this matters to you.
- Logout flushes the whole session (`session.flush()`); any other data
  stored in the session is discarded along with it.
- The session token is compared with `hmac.compare_digest`.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

