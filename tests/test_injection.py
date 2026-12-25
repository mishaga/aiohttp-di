"""Tests of dependency injection."""

from collections.abc import Callable
from functools import partial
from inspect import Signature
from typing import Any
from unittest.mock import Mock

import pytest
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from pytest_aiohttp import AiohttpClient

from aiohttp_di import (
    AsynchronousFactoryError,
    CircularDependencyError,
    DuplicateDependencyError,
    FrozenApplicationError,
    GeneratorFactoryError,
    MissingDependencyError,
    UnresolvedAnnotationError,
    provide,
)

from .factories import (
    AsyncIteratingUsersRepositoryFactory,
    AsyncUsersRepositoryFactory,
    IteratingUsersRepositoryFactory,
    create_storage,
    create_storage_from_chicken,
    create_storage_from_repositories,
    create_storage_positionally,
    create_storage_without_annotation,
    create_users_repository,
    create_users_repository_providing_service,
    create_users_repository_providing_storage,
    iterate_users_repository,
    iterate_users_repository_synchronously,
    telegram_client_context,
)
from .postponed_factories import (
    create_storage_from_chicken_box,
    create_storage_from_chicken_generic,
    create_storage_postponed,
)
from .postponed_services import PostponedBox, PostponedCoop, PostponedIntBox, PostponedRepositories
from .services import (
    Box,
    Chicken,
    Egg,
    NotificationService,
    RemoteStorage,
    Repositories,
    Storage,
    TelegramClient,
    UsersRepository,
)
from .views import BoxView, StorageView, UserView


async def test_view_receives_dependencies(aiohttp_client: AiohttpClient) -> None:
    """Dependencies are shared between requests and may be provided in any order."""
    app = web.Application()
    app.add_routes([web.view("/users", UserView)])
    provide(app, NotificationService, factory=NotificationService)
    provide(app, UsersRepository, factory=UsersRepository)
    provide(app, TelegramClient, factory=TelegramClient)
    client = await aiohttp_client(app)

    first = await (await client.get("/users")).json()
    second = await (await client.get("/users")).json()

    assert first == second
    assert first == {"path": "/users", "service_id": first["service_id"], "same_client": True, "retries": 3}


async def test_view_of_subapp_uses_dependencies_of_parent(aiohttp_client: AiohttpClient) -> None:
    """The view looks for dependencies in its own application and then in parent ones."""
    root, child = web.Application(), web.Application()
    child.add_routes([web.view("/users", UserView)])
    for cls in (NotificationService, TelegramClient, UsersRepository):
        provide(root, cls, factory=cls)
    provide(child, UsersRepository, factory=UsersRepository)
    root.add_subapp("/child", child)
    client = await aiohttp_client(root)

    response = await client.get("/child/users")

    assert (await response.json())["same_client"] is True


async def test_missing_dependency_of_service() -> None:
    """The application does not start."""
    app = web.Application()
    provide(app, NotificationService, factory=NotificationService)
    provide(app, UsersRepository, factory=UsersRepository)

    with pytest.raises(MissingDependencyError, match="`telegram_client` into NotificationService: TelegramClient"):
        await web.AppRunner(app).setup()


async def test_circular_dependency() -> None:
    """The application does not start."""
    app = web.Application()
    provide(app, Chicken, factory=Chicken)
    provide(app, Egg, factory=Egg)

    with pytest.raises(CircularDependencyError, match="Chicken -> Egg -> Chicken"):
        await web.AppRunner(app).setup()


@pytest.mark.parametrize("first", [{"instance": UsersRepository()}, {"factory": UsersRepository}])
@pytest.mark.parametrize("second", [{"instance": UsersRepository()}, {"factory": UsersRepository}])
def test_duplicate_dependency(first: dict[str, Any], second: dict[str, Any]) -> None:
    """The same class can not be provided twice."""
    app = web.Application()
    provide(app, UsersRepository, **first)

    with pytest.raises(DuplicateDependencyError, match="UsersRepository"):
        provide(app, UsersRepository, **second)


async def test_instance(aiohttp_client: AiohttpClient) -> None:
    """Existing objects are injected as is."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, Storage, instance=RemoteStorage("https://instance", repository))  # type: ignore[type-abstract]
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/storage")

    assert await response.json() == {"url": "https://instance", "repository_id": id(repository)}


@pytest.mark.parametrize(
    ("factory", "url"),
    [
        (create_storage, "https://function"),
        (create_storage_positionally, "https://positional"),
        (partial(RemoteStorage, url="https://partial"), "https://partial"),
        (lambda: RemoteStorage("https://lambda", UsersRepository()), "https://lambda"),
    ],
)
async def test_factory(aiohttp_client: AiohttpClient, factory: Callable[..., Storage], url: str) -> None:
    """Factories create implementations of the interface, their parameters are injected."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, Storage, factory=factory)  # type: ignore[type-abstract]
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/storage")

    assert await response.json() == {"url": url, "repository_id": id(repository)}


async def test_factory_is_called_once(aiohttp_client: AiohttpClient) -> None:
    """The factory is called on startup and never again."""
    factory = Mock(return_value=UsersRepository(), __signature__=Signature())
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, UsersRepository, factory=factory)
    provide(app, Storage, factory=create_storage)  # type: ignore[type-abstract]
    factory.assert_not_called()

    client = await aiohttp_client(app)
    factory.assert_called_once_with()
    await client.get("/storage")
    await client.get("/storage")

    factory.assert_called_once_with()


async def test_arguments_bound_by_partial_are_not_replaced(aiohttp_client: AiohttpClient) -> None:
    """Keyword arguments bound by `functools.partial` are passed as is, even if their classes are provided."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, Storage, factory=partial(RemoteStorage, url="https://partial"))  # type: ignore[type-abstract]
    provide(app, UsersRepository, instance=repository)
    provide(app, str, instance="https://provided")
    client = await aiohttp_client(app)

    response = await client.get("/storage")

    assert await response.json() == {"url": "https://partial", "repository_id": id(repository)}


@pytest.mark.parametrize(
    ("factory", "name"),
    [
        (create_storage, "create_storage"),
        (partial(create_storage), r"functools\.partial\(.+\)"),
    ],
)
async def test_missing_dependency_of_factory(factory: Callable[..., Storage], name: str) -> None:
    """The application does not start, the message contains the factory."""
    app = web.Application()
    provide(app, Storage, factory=factory)  # type: ignore[type-abstract]

    with pytest.raises(MissingDependencyError, match=f"`users_repository` into {name}: UsersRepository"):
        await web.AppRunner(app).setup()


@pytest.mark.parametrize(
    "arguments",
    [
        {},
        {"instance": None},
        {"factory": None},
        {"instance": UsersRepository(), "factory": UsersRepository},
    ],
)
def test_instance_and_factory_are_mutually_exclusive(arguments: dict[str, Any]) -> None:
    """Exactly one of them has to be passed."""
    with pytest.raises(TypeError, match="Exactly one of `instance` and `factory`"):
        provide(web.Application(), UsersRepository, **arguments)


@pytest.mark.parametrize("factory", [create_users_repository, iterate_users_repository])
def test_asynchronous_factory(factory: Callable[..., Any]) -> None:
    """Asynchronous factories are rejected instead of injecting coroutines or asynchronous generators."""
    with pytest.raises(AsynchronousFactoryError, match=r"Asynchronous factories .+ of UsersRepository"):
        provide(web.Application(), UsersRepository, factory=factory)


@pytest.mark.parametrize("factory", [AsyncUsersRepositoryFactory(), AsyncIteratingUsersRepositoryFactory()])
async def test_asynchronous_callable_factory(factory: Callable[..., Any]) -> None:
    """The coroutine or the generator is detected when the factory is called, the application does not start."""
    app = web.Application()
    provide(app, UsersRepository, factory=factory)

    with pytest.raises(AsynchronousFactoryError, match=r"Asynchronous factories .+ of UsersRepository"):
        await web.AppRunner(app).setup()


@pytest.mark.parametrize(
    "factory", [iterate_users_repository_synchronously, partial(iterate_users_repository_synchronously)]
)
def test_generator_factory(factory: Callable[..., Any]) -> None:
    """Generator factories are rejected instead of injecting generators."""
    with pytest.raises(GeneratorFactoryError, match=r"Generator factories .+ of UsersRepository"):
        provide(web.Application(), UsersRepository, factory=factory)


async def test_generator_callable_factory() -> None:
    """The generator is detected when the factory is called, the application does not start."""
    factory: Callable[..., Any] = IteratingUsersRepositoryFactory()  # type checkers detect it, unlike the runtime
    app = web.Application()
    provide(app, UsersRepository, factory=factory)

    with pytest.raises(GeneratorFactoryError, match=r"Generator factories .+ of UsersRepository"):
        await web.AppRunner(app).setup()


async def test_class_without_init(aiohttp_client: AiohttpClient) -> None:
    """Parameters of `__new__` are injected if the class does not define `__init__`."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, Storage, factory=create_storage_from_repositories)  # type: ignore[type-abstract]
    provide(app, Repositories, factory=Repositories)
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/storage")

    assert await response.json() == {"url": "https://named-tuple", "repository_id": id(repository)}


async def test_parameter_without_annotation() -> None:
    """The application does not start, the message explains why."""
    app = web.Application()
    provide(app, Storage, factory=create_storage_without_annotation)  # type: ignore[type-abstract]
    provide(app, UsersRepository, factory=UsersRepository)

    with pytest.raises(MissingDependencyError, match=r"`users_repository` into .+ neither an annotation nor a default"):
        await web.AppRunner(app).setup()


async def test_unresolved_annotation() -> None:
    """Classes imported only for type checkers can not be injected, the message names the factory."""
    app = web.Application()
    provide(app, Storage, factory=create_storage_from_chicken)  # type: ignore[type-abstract]

    with pytest.raises(UnresolvedAnnotationError, match="`chicken` into create_storage_from_chicken: `Chicken` is"):
        await web.AppRunner(app).setup()


@pytest.mark.parametrize("factory", [create_storage_from_chicken_box, create_storage_from_chicken_generic])
async def test_unresolved_annotation_of_postponed_factory(factory: Callable[..., Storage]) -> None:
    """The name which can not be resolved is found in arguments of the annotation too."""
    app = web.Application()
    provide(app, Storage, factory=factory)  # type: ignore[type-abstract]

    with pytest.raises(UnresolvedAnnotationError, match=f"into {factory.__name__}: `Chicken` is not defined"):
        await web.AppRunner(app).setup()


async def test_return_type_imported_for_type_checking(aiohttp_client: AiohttpClient) -> None:
    """The return annotation of the factory is not evaluated, as it is never injected."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, Storage, factory=create_storage_postponed)  # type: ignore[type-abstract]
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/storage")

    assert await response.json() == {"url": "https://postponed", "repository_id": id(repository)}


@pytest.mark.parametrize("factory", [Box[int], partial(Box[int])])
async def test_generic_class(aiohttp_client: AiohttpClient, factory: Callable[..., Box[int]]) -> None:
    """Parameters of the generic class are injected, the class is provided together with its type argument."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/box", BoxView)])
    provide(app, Box[int], factory=factory)
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/box")

    assert await response.json() == {"repository_id": id(repository)}


async def test_generic_class_with_postponed_annotations() -> None:
    """Type parameters of the class are available to string annotations of its `__init__`."""
    repository = UsersRepository()
    app = web.Application()
    provide(app, PostponedBox[int], factory=PostponedBox[int])
    provide(app, UsersRepository, instance=repository)

    async with TestClient(TestServer(app)):
        pass


async def test_generic_class_with_inherited_init() -> None:
    """Type parameters of the class which defines `__init__` are available to its string annotations."""
    repository = UsersRepository()
    app = web.Application()
    provide(app, PostponedIntBox, factory=PostponedIntBox)
    provide(app, UsersRepository, instance=repository)

    async with TestClient(TestServer(app)):
        pass


async def test_named_tuple_with_postponed_annotations() -> None:
    """String annotations of fields of the named tuple are evaluated in the module of its class."""
    app = web.Application()
    provide(app, PostponedRepositories, factory=PostponedRepositories)
    provide(app, UsersRepository, factory=UsersRepository)

    async with TestClient(TestServer(app)):
        pass


async def test_unresolved_annotation_of_named_tuple() -> None:
    """The field of the named tuple whose class is imported only for type checkers can not be injected."""
    app = web.Application()
    provide(app, PostponedCoop, factory=PostponedCoop)

    with pytest.raises(UnresolvedAnnotationError, match="`chicken` into PostponedCoop: `Chicken` is not defined"):
        await web.AppRunner(app).setup()


def test_duplicate_generic_class() -> None:
    """The message contains the type argument."""
    app = web.Application()
    provide(app, Box[int], factory=Box[int])
    provide(app, Box[str], factory=Box[str])

    with pytest.raises(DuplicateDependencyError, match=r"Box\[int\] is already registered"):
        provide(app, Box[int], factory=Box[int])


def test_frozen_application() -> None:
    """The sub-application is frozen by `add_subapp`, nothing is registered in it."""
    root, child = web.Application(), web.Application()
    root.add_subapp("/child", child)

    for _ in range(2):  # the first attempt does not leave the half-created container behind
        with pytest.raises(FrozenApplicationError, match="Can not provide UsersRepository"):
            provide(child, UsersRepository, factory=UsersRepository)


async def test_frozen_application_with_container(aiohttp_client: AiohttpClient) -> None:
    """Classes can be provided to the started application, e.g. in its cleanup context, if it has the container."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, Storage, factory=create_storage)  # type: ignore[type-abstract]
    app.on_startup.freeze()

    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/storage")
    assert (await response.json())["repository_id"] == id(repository)


async def test_coroutine_instance() -> None:
    """The coroutine is rejected, it is the instance which is not awaited."""
    with pytest.raises(TypeError, match="The instance of UsersRepository is a coroutine, it has to be awaited"):
        provide(web.Application(), UsersRepository, instance=create_users_repository())


async def test_factory_provides_class_on_startup(aiohttp_client: AiohttpClient) -> None:
    """The class provided by the factory while the application starts is created on startup too."""
    app = web.Application()
    app.add_routes([web.view("/storage", StorageView)])
    provide(app, web.Application, instance=app)
    provide(app, UsersRepository, factory=create_users_repository_providing_storage)
    client = await aiohttp_client(app)

    response = await client.get("/storage")

    assert (await response.json())["url"] == "https://function"


async def test_factory_provides_broken_class_on_startup() -> None:
    """The class provided by the factory while the application starts does not let it start if it can not be created."""
    app = web.Application()
    provide(app, web.Application, instance=app)
    provide(app, UsersRepository, factory=create_users_repository_providing_service)

    with pytest.raises(MissingDependencyError, match="`telegram_client` into NotificationService: TelegramClient"):
        await web.AppRunner(app).setup()


async def test_restart() -> None:
    """Classes provided while the application runs are forgotten on cleanup, factories are called again."""
    factory = Mock(side_effect=UsersRepository, __signature__=Signature())
    app = web.Application()
    app.add_routes([web.view("/users", UserView)])
    app.cleanup_ctx.append(telegram_client_context)
    provide(app, NotificationService, factory=NotificationService)
    provide(app, UsersRepository, factory=factory)
    starts = 2

    for _ in range(starts):
        async with TestClient(TestServer(app)) as client:
            response = await client.get("/users")
            assert (await response.json())["same_client"] is True  # the service has the client of the current run

    assert factory.call_count == starts


async def test_restart_after_failed_startup() -> None:
    """Classes provided while the application starts are forgotten on cleanup even if it does not start."""
    factory = Mock(side_effect=[RuntimeError("database is not ready"), UsersRepository()], __signature__=Signature())
    app = web.Application()
    app.add_routes([web.view("/users", UserView)])
    app.cleanup_ctx.append(telegram_client_context)
    provide(app, NotificationService, factory=NotificationService)
    provide(app, UsersRepository, factory=factory)
    runner = web.AppRunner(app)  # `web.run_app()` cleans up the runner the same way
    with pytest.raises(RuntimeError, match="database is not ready"):
        await runner.setup()
    await runner.cleanup()

    async with TestClient(TestServer(app)) as client:
        response = await client.get("/users")

        assert (await response.json())["same_client"] is True


async def test_restart_after_failed_startup_without_cleanup() -> None:
    """Leftovers of the failed run are forgotten on the next start if the application is not cleaned up."""
    factory = Mock(side_effect=UsersRepository, __signature__=Signature())
    storage = RemoteStorage("https://restart", UsersRepository())
    failing_factory = Mock(side_effect=[RuntimeError("database is not ready"), storage], __signature__=Signature())
    app = web.Application()
    app.add_routes([web.view("/users", UserView)])
    app.cleanup_ctx.append(telegram_client_context)
    provide(app, UsersRepository, factory=factory)  # it is created before the startup fails
    provide(app, Storage, factory=failing_factory)  # type: ignore[type-abstract]
    provide(app, NotificationService, factory=NotificationService)
    starts = 2
    with pytest.raises(RuntimeError, match="database is not ready"):
        await web.AppRunner(app).setup()  # no cleanup, like in `aiohttp_client` when the application fails to start

    async with TestClient(TestServer(app)) as client:
        response = await client.get("/users")

        assert (await response.json())["same_client"] is True
    assert factory.call_count == starts


async def test_restart_of_sub_application_after_failed_startup() -> None:
    """The sub-application starts again, though aiohttp does not exit its cleanup contexts when the startup fails."""
    factory = Mock(side_effect=[RuntimeError("database is not ready"), UsersRepository()], __signature__=Signature())
    root, child = web.Application(), web.Application()
    child.add_routes([web.view("/users", UserView)])
    child.cleanup_ctx.append(telegram_client_context)
    provide(child, NotificationService, factory=NotificationService)
    provide(child, UsersRepository, factory=UsersRepository)
    root.add_subapp("/child", child)
    provide(root, UsersRepository, factory=factory)  # it is called when the sub-application is already started
    runner = web.AppRunner(root)
    with pytest.raises(RuntimeError, match="database is not ready"):
        await runner.setup()
    await runner.cleanup()

    async with TestClient(TestServer(root)) as client:
        response = await client.get("/child/users")

        assert (await response.json())["same_client"] is True  # the service has the client of the current run
