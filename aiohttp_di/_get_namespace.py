"""Lookup of names which annotations refer to."""

import sys
from functools import partial


def get_namespace(target: object, /) -> dict[str, object]:
    """Return global names of the module where the function or the class is defined.

    It is empty if the module is not known, e.g. for methods of built-in classes.
    """
    while isinstance(target, partial):
        target = target.func
    name = getattr(target, "__module__", None)
    module = sys.modules.get(name) if isinstance(name, str) else None
    return {} if module is None else vars(module)
