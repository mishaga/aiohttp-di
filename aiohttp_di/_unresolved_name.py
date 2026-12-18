"""Placeholders of names which do not exist at runtime."""

from typing import Any


class UnresolvedName(type):
    """Metaclass of placeholders which replace names that are imported only for type checkers.

    Placeholders are classes, so annotations like `Repository | None` or `Repository[User]` are still evaluated.
    """

    def __getattr__(cls, name: str) -> Any:  # noqa: ANN401
        """Return the placeholder of the attribute, e.g. of `web.Request` when `web` is not imported."""
        if name.startswith("__"):  # otherwise e.g. `__typing_subst__` would exist, and it would look like a `TypeVar`
            raise AttributeError(name)
        return UnresolvedName(f"{cls.__name__}.{name}", (), {})

    def __getitem__(cls, item: object) -> Any:  # noqa: ANN401
        """Return the placeholder itself, e.g. for `Repository[User]` when `Repository` is not imported."""
        return cls
