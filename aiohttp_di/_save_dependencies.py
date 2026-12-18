"""Startup handler which runs before everything else."""

from aiohttp import web

from ._constants import CONTAINER_KEY


async def save_dependencies(app: web.Application) -> None:
    """Remember what is provided before the application starts, so it can be started again after the cleanup."""
    app[CONTAINER_KEY].save()
