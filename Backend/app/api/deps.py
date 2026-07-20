"""
Shim module — all features/ files import `from app.api.deps import ...`.
The real implementation lives in app/dependencies/deps.py.
"""
from app.dependencies.deps import (  # noqa: F401
    get_current_user,
    get_current_user_optional,
    blacklist_key,
    oauth2_scheme,
    oauth2_scheme_optional,
)

__all__ = [
    "get_current_user",
    "get_current_user_optional",
    "blacklist_key",
    "oauth2_scheme",
    "oauth2_scheme_optional",
]
