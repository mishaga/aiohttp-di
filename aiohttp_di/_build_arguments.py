"""Building of factory arguments."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._exceptions import MissingDependencyError
from ._get_dependencies import get_dependencies

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._container import Container


def build_arguments(
    factory: Callable[..., object],
    container: Container,
    path: tuple[type, ...],
) -> tuple[list[Any], dict[str, Any]]:
    """Return positional and keyword arguments to call the factory with.

    Args:
        factory: The class or the function which is going to be called.
        container: Where to look for dependencies.
        path: Classes which are being created right now, it is used to detect cycles.
    """
    args: list[Any] = []
    kwargs: dict[str, Any] = {}
    for dependency in get_dependencies(factory):
        if dependency.annotation in container:
            value = container.get(dependency.annotation, path)
        elif dependency.has_default:
            if not dependency.positional_only:
                continue
            value = dependency.default  # the following positional arguments can not be passed without it
        else:
            raise MissingDependencyError(factory, dependency.name, dependency.annotation)

        if dependency.positional_only:
            args.append(value)
        else:
            kwargs[dependency.name] = value
    return args, kwargs
