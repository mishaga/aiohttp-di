"""View of the example."""

from dataclasses import asdict

from aiohttp import web

from aiohttp_di import InjectableView

from ._notification_service import NotificationService
from ._user import User
from ._users_repository import UsersRepository


class UserView(InjectableView):
    """View with several dependencies."""

    def __init__(
        self,
        request: web.Request,
        users_repository: UsersRepository,
        notification_service: NotificationService,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__users_repository = users_repository
        self.__notification_service = notification_service

    async def get(self) -> web.Response:
        """Return the user."""
        return web.json_response(asdict(await self.__get_user()))

    async def patch(self) -> web.Response:
        """Rename the user and notify them."""
        user = await self.__get_user()
        data = await self.request.json()
        await self.__users_repository.rename(user.id, data["name"])
        await self.__notification_service.notify_renamed(user.id)
        return web.json_response(asdict(await self.__get_user()))

    async def __get_user(self) -> User:
        user = await self.__users_repository.get(int(self.request.match_info["user_id"]))
        if user is None:
            raise web.HTTPNotFound
        return user
