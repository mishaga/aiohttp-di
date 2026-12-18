"""Creation of the application."""

from aiohttp import web

from aiohttp_di import provide, validate_views

from ._greeting_service import GreetingService
from ._hello_view import HelloView


def create_app() -> web.Application:
    """Create the application with all its routes and dependencies."""
    app = web.Application()
    app.add_routes([web.view("/hello", HelloView)])

    provide(app, GreetingService, factory=GreetingService)
    validate_views(app)  # fail right away if a view depends on a class which is not provided

    return app
