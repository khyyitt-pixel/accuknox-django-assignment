from django.apps import AppConfig


class DemoConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "demo"

    def ready(self):
        # Importing the module connects the receivers below to the signal.
        # Django calls ready() once, when the app is loaded.
        from . import signals  # noqa: F401
