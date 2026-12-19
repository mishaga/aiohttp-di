"""Registration of dependencies."""

from collections.abc import Callable
from inspect import isasyncgenfunction, iscoroutine, iscoroutinefunction, isgeneratorfunction
from typing import overload

from aiohttp import web

from ._constants import CONTAINER_KEY
from ._container import Container
from ._create_dependencies import create_dependencies
from ._exceptions import AsynchronousFactoryError, FrozenApplicationError, GeneratorFactoryError
from ._get_name import get_name
from ._manage_dependencies import manage_dependencies


@overload
def provide[T](
    app: web.Application,
    cls: type[T],
    /,
    *,
    instance: T,
) -> None: ...


@overload
def provide[T](
    app: web.Application,
    cls: type[T],
    /,
    *,
    factory: Callable[..., T],
) -> None: ...


def provide(
    app: web.Application,
    cls: type,
    /,
    *,
    instance: object | None = None,
    factory: Callable[..., object] | None = None,
) -> None:
    """Make the class available for injection into views and factories of other classes.

    Exactly one of `instance` and `factory` has to be passed. Classes can be provided in any order.

    Args:
        app: The application. Its views and views of its sub-applications can depend on the class.
        cls: The class which views and factories use as the annotation of the parameter.
        instance: The object to inject.
        factory: The class itself, its subclass or a function which creates the object to inject. It is called once,
            on the application startup, inside the running event loop. Its annotated parameters are injected too,
            they have to be provided to the same application.

    Raises:
        TypeError: Both `instance` and `factory` are passed, or none of them is passed, or the instance is a coroutine.
        AsynchronousFactoryError: The factory is a coroutine function or an asynchronous generator function. It is
            a subclass of `TypeError`.
        GeneratorFactoryError: The factory is a generator function. It is a subclass of `TypeError`.
        DuplicateDependencyError: The class is already provided to the application.
        FrozenApplicationError: Nothing is provided to the application before it is started or added as
            a sub-application. It is a subclass of `RuntimeError`.
    """
    if (instance is None) == (factory is None):
        msg = "Exactly one of `instance` and `factory` has to be passed, and it can not be None"
        raise TypeError(msg)
    if iscoroutinefunction(factory) or isasyncgenfunction(factory):
        raise AsynchronousFactoryError(cls)
    if isgeneratorfunction(factory):
        raise GeneratorFactoryError(cls)
    if iscoroutine(instance):
        instance.close()  # otherwise Python warns that the coroutine is never awaited
        msg = f"The instance of {get_name(cls)} is a coroutine, it has to be awaited before it is provided"
        raise TypeError(msg)

    if CONTAINER_KEY not in app:
        if app.on_startup.frozen or app.cleanup_ctx.frozen:  # the container would never be filled otherwise
            raise FrozenApplicationError(cls)
        app.cleanup_ctx.insert(0, manage_dependencies)  # before other cleanup contexts, which may provide more classes
        app.on_startup.append(create_dependencies)
        app[CONTAINER_KEY] = Container()

    if factory is None:
        app[CONTAINER_KEY].register_instance(cls, instance)
    else:
        app[CONTAINER_KEY].register_factory(cls, factory)
