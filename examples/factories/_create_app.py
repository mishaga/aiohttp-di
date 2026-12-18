"""Creation of the application."""

from functools import partial

from aiohttp import web

from aiohttp_di import provide, validate_views

from ._create_password_generator import create_password_generator
from ._password_generator import PasswordGenerator
from ._password_view import PasswordView
from ._requests_limiter import RequestsLimiter
from ._settings import Settings


def create_app() -> web.Application:
    """Create the application with all its routes and dependencies."""
    app = web.Application()
    app.add_routes([web.view("/password", PasswordView)])

    provide(app, Settings, instance=Settings(password_length=16))
    provide(app, PasswordGenerator, factory=create_password_generator)
    provide(app, RequestsLimiter, factory=partial(RequestsLimiter, limit=3))
    validate_views(app)  # fail right away if a view depends on a class which is not provided

    return app
