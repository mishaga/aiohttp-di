"""Evaluation of annotations which are left as references."""

from collections.abc import Mapping
from typing import ForwardRef


def evaluate_reference(
    annotation: object,
    global_names: dict[str, object],
    local_names: Mapping[str, object],
) -> object:
    """Return what the string or `ForwardRef` refers to, any other annotation is returned as is.

    `inspect.signature()` leaves such annotations in two cases. `typing.NamedTuple` turns string annotations of its
    fields into `ForwardRef`, and global names of its `__new__` are not the ones of the module of the class. And strings
    are not evaluated together with lazily evaluated annotations since Python 3.14, see `get_signature()`.

    The reference which can not be resolved is returned as `ForwardRef`, it is not an error by itself.
    """
    if isinstance(annotation, str):
        annotation = ForwardRef(annotation)
    if not isinstance(annotation, ForwardRef):
        return annotation
    try:
        # `inspect.signature()` evaluates string annotations in the same way, they are written by the developer
        return eval(annotation.__forward_arg__, global_names, dict(local_names))  # noqa: S307
    except NameError:
        return annotation
