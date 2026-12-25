"""Storage of registered classes and their instances."""

from collections.abc import Callable
from inspect import isasyncgen, iscoroutine, isgenerator

from ._build_arguments import build_arguments
from ._exceptions import (
    AsynchronousFactoryError,
    CircularDependencyError,
    DuplicateDependencyError,
    GeneratorFactoryError,
)


class Container:
    """Keeps exactly one instance of each registered class."""

    __slots__ = (
        "__factories",
        "__instances",
        "__saved",
    )

    def __init__(self) -> None:
        """Create an empty container."""
        self.__factories: dict[type, Callable[..., object]] = {}
        self.__instances: dict[type, object] = {}
        self.__saved: tuple[dict[type, Callable[..., object]], dict[type, object]] | None = None

    def __contains__(self, cls: object) -> bool:
        """Check whether the class is registered."""
        try:
            return cls in self.__instances or cls in self.__factories
        except TypeError:  # the annotation is not hashable, e.g. `Annotated[int, {}]`, so it can not be registered
            return False

    def register_instance(self, cls: type, instance: object) -> None:
        """Make the existing object available for injection."""
        if cls in self:
            raise DuplicateDependencyError(cls)
        self.__instances[cls] = instance

    def register_factory(self, cls: type, factory: Callable[..., object]) -> None:
        """Make the result of the factory available for injection."""
        if cls in self:
            raise DuplicateDependencyError(cls)
        self.__factories[cls] = factory

    def get(self, cls: type, path: tuple[type, ...] = ()) -> object:
        """Return the instance of the registered class, create it if needed."""
        if cls not in self.__instances:
            if cls in path:
                raise CircularDependencyError((*path[path.index(cls) :], cls))
            factory = self.__factories[cls]
            args, kwargs = build_arguments(factory, self, (*path, cls))
            instance = factory(*args, **kwargs)
            # `provide` can not detect every asynchronous or generator factory, e.g. an object with `async def __call__`
            if iscoroutine(instance):
                instance.close()  # otherwise Python warns that the coroutine is never awaited
                raise AsynchronousFactoryError(cls)
            if isasyncgen(instance):
                raise AsynchronousFactoryError(cls)
            if isgenerator(instance):
                raise GeneratorFactoryError(cls)
            self.__instances[cls] = instance
        return self.__instances[cls]

    def create_all(self) -> None:
        """Create instances of all registered classes, including the ones which factories register meanwhile."""
        while pending := [cls for cls in self.__factories if cls not in self.__instances]:
            for cls in pending:
                self.get(cls)

    def save(self) -> None:
        """Remember registered classes and existing instances, so `restore()` can return to them.

        If the previous call is not followed by `restore()`, the container returns to what it remembers first.
        Otherwise everything that the unfinished run has left would be remembered as provided in advance.
        """
        self.restore()
        self.__saved = self.__factories.copy(), self.__instances.copy()

    def restore(self) -> None:
        """Forget classes registered and instances created after the last call of `save()`."""
        if self.__saved is not None:
            self.__factories, self.__instances = self.__saved
            self.__saved = None
