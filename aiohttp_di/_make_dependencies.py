"""Conversion of parameters to dependencies."""

from collections.abc import Callable, Iterable
from inspect import Parameter

from ._dependency import Dependency
from ._exceptions import UnresolvedAnnotationError
from ._find_unresolved_name import find_unresolved_name


def make_dependencies(target: Callable[..., object], parameters: Iterable[Parameter], /) -> tuple[Dependency, ...]:
    """Return dependencies described by parameters of the target, `*args` and `**kwargs` are skipped.

    Raises:
        UnresolvedAnnotationError: An annotation refers to a name which does not exist at runtime.
    """
    dependencies: list[Dependency] = []
    for parameter in parameters:
        if parameter.kind in {Parameter.VAR_POSITIONAL, Parameter.VAR_KEYWORD}:
            continue
        if (unresolved_name := find_unresolved_name(parameter.annotation)) is not None:
            raise UnresolvedAnnotationError(target, parameter.name, unresolved_name)
        dependencies.append(
            Dependency(
                name=parameter.name,
                annotation=parameter.annotation,
                has_default=parameter.default is not Parameter.empty,
                default=parameter.default,
                positional_only=parameter.kind is Parameter.POSITIONAL_ONLY,
            ),
        )
    return tuple(dependencies)
