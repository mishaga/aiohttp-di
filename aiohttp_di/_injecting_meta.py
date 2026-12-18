"""Metaclass which creates views together with their dependencies."""

from abc import ABCMeta
from typing import Any

from ._build_view_arguments import build_view_arguments


class InjectingMeta(ABCMeta):  # `web.View` is an abstract class, so the metaclass has to extend `ABCMeta`
    """Passes dependencies to `__init__` when aiohttp creates the view as `View(request)`."""

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:  # noqa: ANN401
        """Create the view, inject dependencies unless anything besides the positional request is passed explicitly.

        Explicit arguments, e.g. in tests, are passed to `__init__` as is, the request may be passed by its name too.
        """
        if len(args) != 1 or kwargs:
            return super().__call__(*args, **kwargs)
        request = args[0]
        dependencies, named_dependencies = build_view_arguments(cls, request.match_info.apps)
        return super().__call__(request, *dependencies, **named_dependencies)
