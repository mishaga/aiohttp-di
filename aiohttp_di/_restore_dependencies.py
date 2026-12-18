"""Cleanup handler of the application."""

from aiohttp import web

from ._constants import CONTAINER_KEY


async def restore_dependencies(app: web.Application) -> None:
    """Forget objects created by factories and classes provided while the application runs, e.g. in cleanup context.

    Otherwise the second start would fail on `provide()` in cleanup context, and services would keep closed resources.
    """
    app[CONTAINER_KEY].restore()
