"""Creation of the admin application."""

from aiohttp import web

from aiohttp_di import provide

from ._report_service import ReportService
from ._report_view import ReportView


def create_admin_app() -> web.Application:
    """Create the application with its own dependency."""
    app = web.Application()
    app.add_routes([web.view("/report", ReportView)])

    # it has to be done before `add_subapp`, which freezes the application
    provide(app, ReportService, factory=ReportService)

    return app
