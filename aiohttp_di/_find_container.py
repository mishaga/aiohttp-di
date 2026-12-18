"""Lookup of dependencies through nested applications."""

from collections.abc import Sequence

from aiohttp import web

from ._constants import CONTAINER_KEY
from ._container import Container


def find_container(apps: Sequence[web.Application], cls: object) -> Container | None:
    """Return the container of the closest application which provides the class.

    Args:
        apps: The application of the view and its parents, the root one goes first.
        cls: The class of the dependency.
    """
    for app in reversed(apps):
        if CONTAINER_KEY in app and cls in app[CONTAINER_KEY]:
            return app[CONTAINER_KEY]
    return None
