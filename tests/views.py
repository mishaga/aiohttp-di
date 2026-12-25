"""Views to test."""

from typing import TYPE_CHECKING, Annotated, Any

from aiohttp import web

from aiohttp_di import InjectableView

from .factories import DEFAULT_USERS_REPOSITORY
from .services import Box, NotificationService, Storage, TelegramClient, UsersRepository

if TYPE_CHECKING:
    from .services import Chicken


class UserView(InjectableView):
    """View with dependencies."""

    def __init__(
        self,
        request: web.Request,
        notification_service: NotificationService,
        telegram_client: TelegramClient,
    ) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.notification_service = notification_service
        self.telegram_client = telegram_client

    async def get(self) -> web.Response:
        """Return details about injected dependencies."""
        return web.json_response(
            {
                "path": self.request.path,
                "service_id": id(self.notification_service),
                "same_client": self.notification_service.telegram_client is self.telegram_client,
                "retries": self.notification_service.retries,
            },
        )


class StorageView(InjectableView):
    """View which depends on the interface."""

    def __init__(self, request: web.Request, storage: Storage, users_repository: UsersRepository) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.__storage = storage
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        """Return details about injected dependencies."""
        return web.json_response(
            {
                "url": self.__storage.get_url(),
                "repository_id": id(self.__users_repository),
            },
        )


class ChildUserView(UserView):
    """View which adds a dependency to the parent one."""

    def __init__(
        self,
        request: web.Request,
        notification_service: NotificationService,
        telegram_client: TelegramClient,
        users_repository: UsersRepository,
    ) -> None:
        """Save dependencies."""
        super().__init__(request, notification_service, telegram_client)
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        """Return details about injected dependencies."""
        return web.json_response(
            {"same_repository": self.notification_service.users_repository is self.__users_repository},
        )


class OptionalView(InjectableView):
    """View whose dependencies have default values."""

    def __init__(
        self,
        request: web.Request,
        telegram_client: TelegramClient | None = None,
        users_repository: UsersRepository = DEFAULT_USERS_REPOSITORY,
        /,
        retries: int = 5,
    ) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.__telegram_client = telegram_client
        self.__users_repository = users_repository
        self.__retries = retries

    async def get(self) -> web.Response:
        """Return which dependencies are injected."""
        return web.json_response(
            {
                "telegram_client": self.__telegram_client is not None,
                "default_users_repository": self.__users_repository is DEFAULT_USERS_REPOSITORY,
                "retries": self.__retries,
            },
        )


class PlainView(InjectableView):
    """View without `__init__`."""

    async def get(self) -> web.Response:
        """Return the path."""
        return web.Response(text=self.request.path)


class VariadicView(InjectableView):
    """View which passes the request to the parent class in `*args`, its dependencies are keyword-only."""

    def __init__(self, *args: Any, users_repository: UsersRepository, **kwargs: Any) -> None:  # noqa: ANN401
        """Save dependencies."""
        super().__init__(*args, **kwargs)
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        """Return the identifier of the injected dependency."""
        return web.json_response({"repository_id": id(self.__users_repository)})


class BoxView(InjectableView):
    """View which depends on the generic class."""

    def __init__(self, request: web.Request, box: Box[int]) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.__box = box

    async def get(self) -> web.Response:
        """Return the identifier of the dependency of the injected class."""
        return web.json_response({"repository_id": id(self.__box.users_repository)})


class UnhashableView(InjectableView):
    """View whose annotations can not be hashed, so nothing can be provided for them."""

    def __init__(
        self,
        request: web.Request,
        retries: Annotated[int, {}] = 5,
        *,
        timeout: Annotated[float, {}],
    ) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.retries = retries
        self.timeout = timeout


class ChickenView(InjectableView):
    """View whose annotation can not be resolved at runtime."""

    def __init__(self, request: web.Request, chicken: "Chicken") -> None:
        """Save dependencies."""
        super().__init__(request)
        self.chicken = chicken


class OrdinaryView(web.View):
    """View which does not use injection."""

    async def get(self) -> web.Response:
        """Return the path."""
        return web.Response(text=self.request.path)


async def handler(request: web.Request) -> web.Response:
    """Return the path."""
    return web.Response(text=request.path)
