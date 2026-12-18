"""View of the example."""

from aiohttp import web

from aiohttp_di import InjectableView

from ._storage import Storage


class StorageView(InjectableView):
    """View which depends on the interface, not on the implementation."""

    def __init__(
        self,
        request: web.Request,
        storage: Storage,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__storage = storage

    async def get(self) -> web.Response:
        """Return the value of the key."""
        return web.Response(text=await self.__storage.read(self.request.match_info["key"]))
