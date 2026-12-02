# Changelog

## Next

## 0.3.0 - 20261202

- Breaking change:
  - build!: require Python >=3.12 and Django >=5.2 (older lines are EOL)
  - feat!: LoginView is now an async view, no longer a FormView subclass
  - feat!: flush the whole session on logout, not just the auth token
- Features:
  - feat: add async support (__acall__, ado_login, ado_logout)
  - feat: support a safe ?next= redirect after login
  - feat: ship type information to consumers via py.typed
- Fixes:
  - fix: validate the request before calling the view
    - Unauthenticated requests no longer trigger view side effects
  - fix: correct misleading error messages and broken example settings
  - fix: compare the session token in constant time
- Refactoring:
  - refactor: raise ImproperlyConfigured when SessionMiddleware is missing
- Tests:
  - test: add middleware order regression tests
- Miscellaneous:
  - chore: remove obsolete default_app_config (dead since Django 4.1; AppConfig.default covers discovery)
  - chore: add strict mypy configuration and annotate the package
  - ci: add a test workflow for the Django/Python support matrix
  - docs: expand the README with settings, async and security notes

## 0.2.3 - 20251112

- Maintenance release

## v0.2.2 - 20220809

- Compatible Django 4.1+
