"""Views whose annotations are strings, they are evaluated only for parameters which are injected."""

from __future__ import annotations

from typing import TYPE_CHECKING

from aiohttp import web

from aiohttp_di import InjectableView

from .services import UsersRepository  # noqa: TC001  it is injected, so it has to be imported at runtime

if TYPE_CHECKING:
    from aiohttp.web import Request

    from . import services
    from .services import Chicken


class PostponedView(InjectableView):
    """The request is not injected, so its class may be imported only for type checkers."""

    def __init__(self, request: Request, users_repository: UsersRepository) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.__users_repository = users_repository

    async def get(self) -> web.Response:
        """Return the identifier of the injected dependency."""
        return web.json_response({"repository_id": id(self.__users_repository)})


class OptionalChickenView(InjectableView):
    """The parameter with the default value is injected if its class is provided, so the class has to exist."""

    def __init__(self, request: Request, chicken: Chicken | None = None) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.chicken = chicken


class QualifiedChickenView(InjectableView):
    """The annotation refers to the attribute of the module which is imported only for type checkers."""

    def __init__(self, request: Request, chicken: services.Chicken) -> None:
        """Save dependencies."""
        super().__init__(request)
        self.chicken = chicken
