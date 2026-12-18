"""Creation of the application."""

from aiohttp import web

from aiohttp_di import provide, validate_views

from ._memory_storage import MemoryStorage
from ._storage import Storage
from ._storage_view import StorageView


def create_app() -> web.Application:
    """Create the application with all its routes and dependencies."""
    app = web.Application()
    app.add_routes([web.view("/storage/{key}", StorageView)])

    provide(app, Storage, factory=MemoryStorage)  # type: ignore[type-abstract]
    validate_views(app)  # fail right away if a view depends on a class which is not provided

    return app
