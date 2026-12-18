"""Constants of the package."""

from typing import Final

from aiohttp import web

from ._container import Container

CONTAINER_KEY: Final[web.AppKey[Container]] = web.AppKey("container", Container)
