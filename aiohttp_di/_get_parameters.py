"""Inspection of signatures of factories."""

from collections.abc import Callable
from functools import partial
from inspect import Parameter

from ._get_signature import get_signature
from ._strip_type_arguments import strip_type_arguments


def get_parameters(factory: Callable[..., object], /) -> list[Parameter]:
    """Return parameters of the factory, or of its `__init__` without `self` if it is a class.

    Keyword arguments bound by `functools.partial` are skipped: they are passed as is, even if their classes are
    provided. Annotations which can not be resolved at runtime are not evaluated, see `get_signature()`.
    """
    target = strip_type_arguments(factory)
    if isinstance(target, type) and target.__init__ is not object.__init__:  # type: ignore[misc]
        # not `signature(target)`: it would describe `__call__` of the metaclass or the overridden `__signature__`
        # type parameters of the class are not visible to string annotations of its methods otherwise,
        # and `__init__` may be inherited from the generic class which has its own type parameters
        owner = next(cls for cls in target.__mro__ if "__init__" in vars(cls))
        type_parameters = {parameter.__name__: parameter for parameter in owner.__type_params__}
        _, *parameters = get_signature(target.__init__, type_parameters).parameters.values()  # type: ignore[misc]
        return parameters
    # functions, and classes which are created by `__new__`, e.g. named tuples
    bound_names = target.keywords if isinstance(target, partial) else {}
    return [
        parameter for parameter in get_signature(target, {}).parameters.values() if parameter.name not in bound_names
    ]
