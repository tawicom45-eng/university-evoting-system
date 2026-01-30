from django.apps import AppConfig


class ElectionsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "elections"
    verbose_name = "Elections"    
    def ready(self):
        """Import signals when the app is ready"""
        import elections.signals  # noqa