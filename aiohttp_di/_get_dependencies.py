"""Inspection of factories."""

from collections.abc import Callable

from ._dependency import Dependency
from ._get_parameters import get_parameters
from ._make_dependencies import make_dependencies


def get_dependencies(factory: Callable[..., object], /) -> tuple[Dependency, ...]:
    """Return dependencies described in parameters of the factory, or of its `__init__` if it is a class.

    Raises:
        UnresolvedAnnotationError: An annotation refers to a name which does not exist at runtime.
    """
    return make_dependencies(factory, get_parameters(factory))
