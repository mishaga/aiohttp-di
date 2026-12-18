"""Evaluation of signatures."""

import sys
from collections.abc import Callable, Mapping
from inspect import Signature, signature

from ._unresolved_name import UnresolvedName

if sys.version_info >= (3, 14):
    from annotationlib import Format


def get_signature(target: Callable[..., object], /, names: Mapping[str, object]) -> Signature:
    """Return the signature with evaluated annotations.

    Names which do not exist at runtime are replaced by placeholders or by `ForwardRef`, it is not an error by itself:
    the request of the view and the return value are never injected, so they may be imported only for type checkers.

    Args:
        target: The function or the class.
        names: Names which are available to annotations besides globals, e.g. type parameters of the class.
    """
    local_names: dict[str, object] = dict(names)
    while True:
        try:
            return signature(target, eval_str=True, locals=local_names)
        except NameError as error:
            if error.name is None or error.name in local_names:
                # annotations of modules without `from __future__ import annotations` are not strings since Python 3.14,
                # they are evaluated lazily, and the placeholder does not get there
                if sys.version_info >= (3, 14):
                    return signature(target, annotation_format=Format.FORWARDREF)
                raise
            local_names[error.name] = UnresolvedName(error.name, (), {})
