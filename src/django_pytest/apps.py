"""Django application configuration."""

from __future__ import annotations

import logging

from django.apps import AppConfig
from django.apps import apps


logger = logging.getLogger(__name__)


class DjangoPytestConfig(AppConfig):
    name = "django_pytest"
    verbose_name = "Django pytest integration"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        from django.conf import settings

        if not getattr(settings, "DJANGO_PYTEST_ADMIN", True):
            return
        # Projects without the Django admin have nothing to patch: not a failure.
        if not apps.is_installed("django.contrib.admin"):
            return
        try:
            from django_pytest.admin import patch_admin

            patch_admin()
        except Exception:
            # Optional feature: never block startup, but never fail silently either.
            logger.exception(
                "django-pytest could not register its admin report view; set DJANGO_PYTEST_ADMIN = False to disable it."
            )
