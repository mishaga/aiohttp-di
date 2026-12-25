"""Views whose annotations are evaluated lazily, the module can be imported only since Python 3.14."""

from typing import TYPE_CHECKING

from aiohttp import web

from aiohttp_di import InjectableView

from .services import UsersRepository

if TYPE_CHECKING:  # the linter targets Python 3.13, where annotations are evaluated eagerly
    from aiohttp.web import Request  # noqa: TC004

    from .services import Chicken  # noqa: TC004


class DeferredView(InjectableView):
    """The request is not injected, so its class may be imported only for type checkers."""

    def __init__(self, request: Request, users_repository: UsersRepository) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        """Return the identifier of the injected dependency."""
        return web.json_response({"repository_id": id(self.__users_repository)})


class DeferredChickenView(InjectableView):
    """The class which is imported only for type checkers is the argument of the annotation."""

    def __init__(self, request: Request, chickens: list[Chicken]) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.chickens = chickens


class DeferredQuotedView(InjectableView):
    """The string annotation is next to the lazily evaluated one which can not be resolved."""

    def __init__(self, request: Request, users_repository: "UsersRepository") -> None:
        """Save dependencies."""
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        """Return the identifier of the injected dependency."""
        return web.json_response({"repository_id": id(self.__users_repository)})
