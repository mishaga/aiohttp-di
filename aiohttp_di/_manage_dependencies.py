"""Cleanup context of the application."""

from collections.abc import AsyncIterator

from aiohttp import web

from ._constants import CONTAINER_KEY


async def manage_dependencies(app: web.Application) -> AsyncIterator[None]:
    """Remember what is provided before the application starts, and forget everything else on cleanup.

    Objects created by factories and classes provided while the application runs, e.g. in cleanup context, are
    forgotten. Otherwise the second start would fail on `provide()` in cleanup context, and services would keep closed
    resources.

    It is the cleanup context and not the handler of `on_cleanup`: aiohttp skips `on_cleanup` handlers when the startup
    fails, but it still exits cleanup contexts, so the application can be started again after the failure too.

    The cleanup context is not always exited: aiohttp does not do it for sub-applications when the startup fails, and
    the failed application may not be cleaned up at all, e.g. by `aiohttp_client` of pytest-aiohttp. So leftovers of
    the previous run are forgotten when the application starts again, see `Container.save()`.
    """
    container = app[CONTAINER_KEY]
    container.save()
    yield
    container.restore()
