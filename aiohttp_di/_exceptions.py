"""Exceptions raised by the package."""

from collections.abc import Callable, Sequence
from inspect import Parameter

from ._get_name import get_name


class DependencyError(Exception):
    """Base class for all errors of the package."""


class DuplicateDependencyError(DependencyError):
    """The class is already registered in the application."""

    def __init__(self, cls: object) -> None:
        """Build the message from the class registered twice."""
        super().__init__(f"{get_name(cls)} is already registered")


class MissingDependencyError(DependencyError):
    """A dependency of the view or of the factory is not registered."""

    def __init__(self, target: Callable[..., object], name: str, annotation: object) -> None:
        """Build the message from the parameter which can not be injected."""
        if annotation is Parameter.empty:
            reason = "the parameter has neither an annotation nor a default value"
        else:
            reason = f"{get_name(annotation)} is not registered"
        super().__init__(f"Can not inject `{name}` into {get_name(target)}: {reason}")


class CircularDependencyError(DependencyError):
    """Classes depend on each other, so none of them can be created."""

    def __init__(self, path: Sequence[object]) -> None:
        """Build the message from the chain of classes which forms the cycle."""
        super().__init__(f"Circular dependency: {' -> '.join(get_name(cls) for cls in path)}")


class UnresolvedAnnotationError(DependencyError):
    """An annotation of the parameter which has to be injected refers to a name which does not exist at runtime."""

    def __init__(self, target: Callable[..., object], name: str, unresolved_name: str) -> None:
        """Build the message from the parameter and the name which can not be resolved."""
        super().__init__(
            f"Can not inject `{name}` into {get_name(target)}: `{unresolved_name}` is not defined at runtime. "
            "Classes which are injected have to be imported at runtime, not only under `if TYPE_CHECKING`",
        )


class AsynchronousFactoryError(DependencyError, TypeError):
    """The factory is asynchronous, so it would create a coroutine instead of the object."""

    def __init__(self, cls: object) -> None:
        """Build the message from the class which is provided."""
        super().__init__(f"Asynchronous factories are not supported: the factory of {get_name(cls)} is asynchronous")


class GeneratorFactoryError(DependencyError, TypeError):
    """The factory is a generator, so it would create the generator instead of the object."""

    def __init__(self, cls: object) -> None:
        """Build the message from the class which is provided."""
        super().__init__(
            f"Generator factories are not supported: the factory of {get_name(cls)} is a generator. "
            "Use cleanup context of the application for objects which have to be closed",
        )


class FrozenApplicationError(DependencyError, RuntimeError):
    """The application is frozen before anything is provided to it, so its dependencies can not be created."""

    def __init__(self, cls: object) -> None:
        """Build the message from the class which is provided."""
        super().__init__(
            f"Can not provide {get_name(cls)}: the application is already started or added as a sub-application. "
            "Provide at least one class before that, e.g. before `add_subapp()`",
        )
