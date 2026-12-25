"""Evaluation of references in signatures."""

from collections.abc import Mapping
from inspect import Signature

from ._evaluate_reference import evaluate_reference


def evaluate_references(
    signature: Signature,
    global_names: dict[str, object],
    local_names: Mapping[str, object],
) -> Signature:
    """Return the signature whose parameters do not refer to their classes by strings or `ForwardRef` if possible.

    Args:
        signature: The signature to look for references in, they are evaluated only on the top level of annotations.
        global_names: Names of the module where the function or the class is defined.
        local_names: Names which are available to annotations besides global ones, e.g. type parameters of the class.
    """
    return signature.replace(
        parameters=[
            parameter.replace(annotation=evaluate_reference(parameter.annotation, global_names, local_names))
            for parameter in signature.parameters.values()
        ],
    )
