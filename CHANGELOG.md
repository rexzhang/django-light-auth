# Changelog

## Next

- fix: validate the request before calling the view
  - Unauthenticated requests no longer trigger view side effects
- build: raise minimum Django to 5.2 (5.0/5.1 are end-of-life upstream)
- refactor: raise ImproperlyConfigured when SessionMiddleware is missing
- chore: remove obsolete default_app_config (dead since Django 4.1; AppConfig.default covers discovery)
- test: add middleware order regression tests
- chore: add strict mypy configuration and annotate the package
- fix: correct misleading error messages and broken example settings

## 0.2.3 - 20251112

- Maintenance release

## v0.2.2 - 20220809

- Compatible Django 4.1+
