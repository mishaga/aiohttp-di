"""Startup handler of the application."""

from aiohttp import web

from ._constants import CONTAINER_KEY


async def create_dependencies(app: web.Application) -> None:
    """Create all provided classes, so a broken dependency does not let the application start."""
    app[CONTAINER_KEY].create_all()
