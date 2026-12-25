"""Classes behind generic aliases."""

from collections.abc import Callable
from functools import partial
from typing import get_origin


def strip_type_arguments(factory: Callable[..., object], /) -> Callable[..., object]:
    """Return the class instead of its generic alias, as `Repository[User]` is created by `Repository`.

    The alias inside of `functools.partial` is replaced too: `inspect.signature()` does not see parameters of the class
    through it.
    """
    if isinstance(factory, partial):
        function = strip_type_arguments(factory.func)
        return factory if function is factory.func else partial(function, *factory.args, **factory.keywords)
    origin = get_origin(factory)
    return origin if isinstance(origin, type) else factory
