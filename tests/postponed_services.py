"""Classes to inject whose annotations are strings."""

from __future__ import annotations

from .services import UsersRepository  # noqa: TC001  it is injected, so it has to be imported at runtime


class PostponedBox[T]:
    """Generic class whose `__init__` refers to its type parameter."""

    def __init__(self, users_repository: UsersRepository, value: T | None = None) -> None:
        """Save dependencies."""
        self.users_repository = users_repository
        self.value = value
