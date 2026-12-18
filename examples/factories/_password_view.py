"""View of the example."""

from aiohttp import web

from aiohttp_di import InjectableView

from ._password_generator import PasswordGenerator
from ._requests_limiter import RequestsLimiter


class PasswordView(InjectableView):
    """View which knows nothing about how its dependencies are created."""

    def __init__(
        self,
        request: web.Request,
        password_generator: PasswordGenerator,
        requests_limiter: RequestsLimiter,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__password_generator = password_generator
        self.__requests_limiter = requests_limiter

    async def get(self) -> web.Response:
        """Return a new password."""
        if not self.__requests_limiter.acquire():
            raise web.HTTPTooManyRequests
        return web.Response(text=self.__password_generator.generate())
