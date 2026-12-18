"""Creation of the site application."""

from aiohttp import web

from ._visit_view import VisitView


def create_site_app() -> web.Application:
    """Create the application which uses only dependencies of the root one."""
    app = web.Application()
    app.add_routes([web.view("/visit", VisitView)])
    return app
