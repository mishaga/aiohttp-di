"""Names of classes and factories in messages."""

from types import BuiltinFunctionType, FunctionType, MethodType


def get_name(target: object, /) -> str:
    """Return the qualified name of the class or the function, or the representation of any other object.

    Generic aliases like `Repository[User]` and `functools.partial` are represented as is, so their arguments are shown.
    """
    if isinstance(target, type | FunctionType | MethodType | BuiltinFunctionType):
        return target.__qualname__
    return repr(target)
