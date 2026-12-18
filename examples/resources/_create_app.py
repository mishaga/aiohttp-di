"""Creation of the application."""

from aiohttp import web

from aiohttp_di import provide, validate_views

from ._client_session import client_session
from ._github_client import GithubClient
from ._github_view import GithubView


def create_app() -> web.Application:
    """Create the application with all its routes and dependencies."""
    app = web.Application()
    app.add_routes([web.view("/github", GithubView)])
    app.cleanup_ctx.append(client_session)
    provide(app, GithubClient, factory=GithubClient)
    validate_views(app)  # fail right away if a view depends on a class which is not provided
    return app
