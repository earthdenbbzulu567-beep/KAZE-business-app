"""Shared Flask-Limiter instance.

Lives in its own module so app.py and auth_bp.py can both import it
without creating a circular import. app.py calls limiter.init_app(app)
during bootstrap — auth_bp.py only needs the limiter object to apply
@limiter.limit decorators.
"""
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="memory://",
    # No default_limits — only explicit @limiter.limit on sensitive routes
)