from django.apps import AppConfig


class ApiConfig(AppConfig):
    name = "api"

    def ready(self):
        # Enregistre les signaux post_delete / post_save.
        from . import signals  # noqa: F401
