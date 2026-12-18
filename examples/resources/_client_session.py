"""Cleanup context of the session."""

from collections.abc import AsyncIterator

from aiohttp import ClientSession, web

from aiohttp_di import provide


async def client_session(app: web.Application) -> AsyncIterator[None]:
    """Create the session, provide it to the application and close it on shutdown."""
    async with ClientSession() as session:
        provide(app, ClientSession, instance=session)
        yield
