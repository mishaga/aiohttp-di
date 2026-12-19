"""Inspection of signatures of factories."""

from collections.abc import Callable
from functools import partial
from inspect import Parameter
from typing import get_origin

from ._get_signature import get_signature


def get_parameters(factory: Callable[..., object], /) -> list[Parameter]:
    """Return parameters of the factory, or of its `__init__` without `self` if it is a class.

    Keyword arguments bound by `functools.partial` are skipped: they are passed as is, even if their classes are
    provided. Annotations which can not be resolved at runtime are not evaluated, see `get_signature()`.
    """
    origin = get_origin(factory)
    target = origin if isinstance(origin, type) else factory  # `Repository[User]` is created by `Repository`
    if isinstance(target, type) and target.__init__ is not object.__init__:  # type: ignore[misc]
        # not `signature(target)`: it would describe `__call__` of the metaclass or the overridden `__signature__`
        # type parameters of the class are not visible to string annotations of its methods otherwise
        type_parameters = {parameter.__name__: parameter for parameter in target.__type_params__}
        _, *parameters = get_signature(target.__init__, type_parameters).parameters.values()  # type: ignore[misc]
        return parameters
    # functions, and classes which are created by `__new__`, e.g. named tuples
    bound_names = factory.keywords if isinstance(factory, partial) else {}
    return [
        parameter for parameter in get_signature(target, {}).parameters.values() if parameter.name not in bound_names
    ]
