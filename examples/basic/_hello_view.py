"""View of the example."""

from aiohttp import web

from aiohttp_di import InjectableView

from ._greeting_service import GreetingService


class HelloView(InjectableView):
    """View which depends on the service."""

    def __init__(
        self,
        request: web.Request,
        greeting_service: GreetingService,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__greeting_service = greeting_service

    async def get(self) -> web.Response:
        """Greet the user."""
        name = self.request.query.get("name", "World")
        return web.Response(text=self.__greeting_service.greet(name))
