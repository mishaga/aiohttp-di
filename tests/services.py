"""Classes to inject."""

import asyncio
from abc import ABC, abstractmethod
from typing import NamedTuple


class TelegramClient:
    """Client without dependencies, it can be created only inside the event loop."""

    def __init__(self) -> None:
        """Remember the running event loop."""
        self.loop = asyncio.get_running_loop()


class UsersRepository:
    """Class without `__init__`."""


class NotificationService:
    """Service which depends on other classes."""

    def __init__(self, telegram_client: "TelegramClient", users_repository: UsersRepository, retries: int = 3) -> None:
        """Save dependencies."""
        self.telegram_client = telegram_client
        self.users_repository = users_repository
        self.retries = retries


class Chicken:
    """The first part of the cycle."""

    def __init__(self, egg: "Egg") -> None:
        """Save dependencies."""
        self.egg = egg


class Egg:
    """The second part of the cycle."""

    def __init__(self, chicken: Chicken) -> None:
        """Save dependencies."""
        self.chicken = chicken


class Storage(ABC):
    """Interface which can not be created."""

    @abstractmethod
    def get_url(self) -> str:
        """Return the address of the storage."""


class RemoteStorage(Storage):
    """Implementation which needs not only injected dependencies."""

    def __init__(self, url: str, users_repository: UsersRepository) -> None:
        """Save dependencies."""
        self.url = url
        self.users_repository = users_repository

    def get_url(self) -> str:
        """Return the address of the storage."""
        return self.url


class Repositories(NamedTuple):
    """Class which is created by `__new__`, it does not have its own `__init__`."""

    users_repository: UsersRepository


class Box[T]:
    """Generic class, it is provided with its type argument."""

    def __init__(self, users_repository: UsersRepository) -> None:
        """Save dependencies."""
        self.users_repository = users_repository
