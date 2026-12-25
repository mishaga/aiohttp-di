"""Classes to inject whose annotations are strings."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from .services import UsersRepository  # noqa: TC001  it is injected, so it has to be imported at runtime

if TYPE_CHECKING:
    from .services import Chicken


class PostponedBox[T]:
    """Generic class whose `__init__` refers to its type parameter."""

    def __init__(self, users_repository: UsersRepository, value: T | None = None) -> None:
        """Save dependencies."""
        self.users_repository = users_repository
        self.value = value


class PostponedIntBox(PostponedBox[int]):
    """Class which inherits `__init__` from the generic one, it has no type parameters of its own."""


class PostponedRepositories(NamedTuple):
    """Named tuple, `typing` turns string annotations of its fields into `ForwardRef`."""

    users_repository: UsersRepository


class PostponedCoop(NamedTuple):
    """Named tuple whose field can not be resolved at runtime."""

    chicken: Chicken
