"""View of the example."""

from aiohttp import web

from aiohttp_di import InjectableView

from ._users_repository import UsersRepository


class UserView(InjectableView):
    """View which depends on the repository."""

    def __init__(
        self,
        request: web.Request,
        users_repository: UsersRepository,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        """Return the name of the user."""
        return web.Response(text=await self.__users_repository.get_name())
