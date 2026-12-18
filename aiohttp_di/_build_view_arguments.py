"""Building of view arguments."""

from collections.abc import Sequence
from typing import Any

from aiohttp import web

from ._exceptions import MissingDependencyError
from ._find_container import find_container
from ._get_view_dependencies import get_view_dependencies


def build_view_arguments(view: type, apps: Sequence[web.Application]) -> tuple[list[Any], dict[str, Any]]:
    """Return positional and keyword arguments to create the view with, except the request.

    Args:
        view: The class of the view.
        apps: The application of the view and its parents, dependencies are looked up in them.
    """
    args: list[Any] = []
    kwargs: dict[str, Any] = {}
    for dependency in get_view_dependencies(view):
        container = find_container(apps, dependency.annotation)
        if container is not None:
            value = container.get(dependency.annotation)
        elif dependency.has_default:
            if not dependency.positional_only:
                continue
            value = dependency.default  # the following positional arguments can not be passed without it
        else:
            raise MissingDependencyError(view, dependency.name, dependency.annotation)

        if dependency.positional_only:
            args.append(value)
        else:
            kwargs[dependency.name] = value
    return args, kwargs
