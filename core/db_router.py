"""
Database router for handling unmanaged models and existing MySQL tables.
"""

class DatabaseRouter:
    """
    A router to control all database operations on models for the
    integration service.
    """
    
    def db_for_read(self, model, **hints):
        """
        Suggest the database that should be used for reads of objects of type
        `model`.
        """
        # Unmanaged models (existing tables) should use the default database
        if hasattr(model._meta, 'managed') and not model._meta.managed:
            return 'default'
        
        # All other models use the default database
        return 'default'

    def db_for_write(self, model, **hints):
        """
        Suggest the database that should be used for writes of objects of type
        `model`.
        """
        # Unmanaged models (existing tables) should use the default database
        if hasattr(model._meta, 'managed') and not model._meta.managed:
            return 'default'
        
        # All other models use the default database
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        """
        Allow any relation if a model in the integration service is involved.
        """
        return True

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Make sure the integration service models get created on the right database.
        """
        # Only create tables for managed models
        if model_name:
            from django.apps import apps
            try:
                model = apps.get_model(app_label, model_name)
                if hasattr(model._meta, 'managed') and not model._meta.managed:
                    return False
            except LookupError:
                pass
        
        return True
