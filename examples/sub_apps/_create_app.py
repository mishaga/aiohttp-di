"""Creation of the root application."""

from aiohttp import web

from aiohttp_di import provide, validate_views

from ._create_admin_app import create_admin_app
from ._create_site_app import create_site_app
from ._visits_counter import VisitsCounter


def create_app() -> web.Application:
    """Create the root application with dependencies shared between sub-applications."""
    app = web.Application()
    provide(app, VisitsCounter, factory=VisitsCounter)
    app.add_subapp("/site", create_site_app())
    app.add_subapp("/admin", create_admin_app())
    validate_views(app)  # fail right away if a view depends on a class which is not provided
    return app
