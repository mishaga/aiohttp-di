"""Search of names which do not exist at runtime in annotations."""

from typing import ForwardRef, get_args

from ._unresolved_name import UnresolvedName


def find_unresolved_name(annotation: object, /) -> str | None:
    """Return the name which can not be resolved, if the annotation or any of its arguments refers to it."""
    if isinstance(annotation, UnresolvedName):
        return annotation.__name__
    if isinstance(annotation, ForwardRef):
        return annotation.__forward_arg__
    arguments = annotation if isinstance(annotation, list) else get_args(annotation)  # `Callable[[A], B]` has a list
    for argument in arguments:
        if (name := find_unresolved_name(argument)) is not None:
            return name
    return None
