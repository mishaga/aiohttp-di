"""Factories whose annotations are strings, they are evaluated only for parameters which are injected."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .services import Box, RemoteStorage, UsersRepository

if TYPE_CHECKING:
    from .services import Chicken, Storage


def create_storage_postponed(users_repository: UsersRepository) -> Storage:
    """Create the storage, the returned class is never injected, so it may be imported only for type checkers."""
    return RemoteStorage("https://postponed", users_repository)


def create_storage_from_chicken_box(box: Box[Chicken]) -> Storage:
    """Create the storage, the argument of the generic annotation can not be resolved at runtime."""
    raise NotImplementedError(box)


def create_storage_from_chicken_generic(chicken: Chicken[int]) -> Storage:  # type: ignore[type-arg]
    """Create the storage, the generic class in the annotation can not be resolved at runtime."""
    raise NotImplementedError(chicken)
