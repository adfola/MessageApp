# Re-exported for backward compatibility.
# The canonical User model lives in app/features/auth/models.py.
# Importing from here ensures SQLAlchemy only registers the table once.
from app.features.auth.models import User  # noqa: F401

__all__ = ["User"]