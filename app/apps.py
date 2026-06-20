"""Django App Configuration for Healthcare CRM Call Logger."""

from django.apps import AppConfig


class HealthcareCrmCallLoggerConfig(AppConfig):
    """Configuration class for the Healthcare CRM Call Logger app."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app'
    verbose_name = 'Healthcare CRM Call Logger'

    def ready(self):
        """Initialize app when Django starts."""
        pass
