"""Base class of views which receive dependencies in `__init__`."""

from aiohttp import web

from ._injecting_meta import InjectingMeta


class InjectableView(web.View, metaclass=InjectingMeta):
    """View whose `__init__` parameters after the request are injected by annotations.

        class UserView(InjectableView):
            def __init__(self, request: web.Request, users_repository: UsersRepository) -> None:
                super().__init__(request)
                self.__users_repository = users_repository

    Dependencies are looked up on every request: first in the application which owns the view, then in its parents.
    The view still can be created with explicit arguments, e.g. in tests: `UserView(request, users_repository=fake)`.
    """
