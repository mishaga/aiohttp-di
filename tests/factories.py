"""Factories of dependencies."""

from collections.abc import AsyncIterator, Iterator
from typing import TYPE_CHECKING, Final

from aiohttp import web

from aiohttp_di import provide

from .services import NotificationService, RemoteStorage, Repositories, Storage, TelegramClient, UsersRepository

if TYPE_CHECKING:
    from .services import Chicken

DEFAULT_USERS_REPOSITORY: Final[UsersRepository] = UsersRepository()


def create_storage(users_repository: UsersRepository) -> RemoteStorage:
    """Create the storage, the parameter is injected."""
    return RemoteStorage("https://function", users_repository)


def create_storage_positionally(
    url: str = "https://positional",
    users_repository: UsersRepository = DEFAULT_USERS_REPOSITORY,
    /,
) -> RemoteStorage:
    """Create the storage, the parameter is injected even though it is positional-only and has a default value."""
    return RemoteStorage(url, users_repository)


def create_storage_from_repositories(repositories: Repositories) -> RemoteStorage:
    """Create the storage from the named tuple."""
    return RemoteStorage("https://named-tuple", repositories.users_repository)


def create_storage_without_annotation(users_repository) -> RemoteStorage:  # type: ignore[no-untyped-def]  # noqa: ANN001
    """Create the storage, the parameter can not be injected."""
    return RemoteStorage("https://unannotated", users_repository)


def create_storage_from_chicken(chicken: "Chicken") -> RemoteStorage:
    """Create the storage, the annotation can not be resolved at runtime."""
    raise NotImplementedError(chicken)


async def create_users_repository() -> UsersRepository:
    """Create the repository asynchronously, it is not supported."""
    return UsersRepository()


class AsyncUsersRepositoryFactory:
    """Asynchronous callable object, it can not be detected before it is called."""

    async def __call__(self) -> UsersRepository:
        """Create the repository asynchronously."""
        return UsersRepository()


async def iterate_users_repository() -> AsyncIterator[UsersRepository]:
    """Create the repository in the asynchronous generator, like in the cleanup context, it is not supported."""
    yield UsersRepository()


class AsyncIteratingUsersRepositoryFactory:
    """Callable object which returns the asynchronous generator, it can not be detected before it is called."""

    async def __call__(self) -> AsyncIterator[UsersRepository]:
        """Create the repository in the asynchronous generator."""
        yield UsersRepository()


def iterate_users_repository_synchronously() -> Iterator[UsersRepository]:
    """Create the repository in the generator, like dependencies with teardown elsewhere, it is not supported."""
    yield UsersRepository()


class IteratingUsersRepositoryFactory:
    """Callable object which returns the generator, it can not be detected before it is called."""

    def __call__(self) -> Iterator[UsersRepository]:
        """Create the repository in the generator."""
        yield UsersRepository()


def create_users_repository_providing_storage(app: web.Application) -> UsersRepository:
    """Create the repository and provide one more class to the application while it starts."""
    provide(app, Storage, factory=create_storage)  # type: ignore[type-abstract]
    return UsersRepository()


def create_users_repository_providing_service(app: web.Application) -> UsersRepository:
    """Create the repository and provide the class whose dependency is missing while the application starts."""
    provide(app, NotificationService, factory=NotificationService)
    return UsersRepository()


async def telegram_client_context(app: web.Application) -> AsyncIterator[None]:
    """Provide the new client every time the application starts, like the session which is closed on cleanup."""
    provide(app, TelegramClient, instance=TelegramClient())
    yield
