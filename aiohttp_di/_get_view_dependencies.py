"""Inspection of views."""

from functools import cache
from inspect import Parameter

from ._dependency import Dependency
from ._get_parameters import get_parameters
from ._make_dependencies import make_dependencies


@cache  # the signature is inspected once per class, not on every request
def get_view_dependencies(view: type, /) -> tuple[Dependency, ...]:
    """Return parameters of `__init__` of the view except the one which receives the request.

    The annotation of the request is not evaluated, so it may be imported only for type checkers.

    Raises:
        UnresolvedAnnotationError: An annotation refers to a name which does not exist at runtime.
    """
    parameters = get_parameters(view)
    if parameters and parameters[0].kind in {Parameter.POSITIONAL_ONLY, Parameter.POSITIONAL_OR_KEYWORD}:
        parameters = parameters[1:]  # otherwise the request goes to `*args`, and all parameters are keyword-only
    return make_dependencies(view, parameters)
