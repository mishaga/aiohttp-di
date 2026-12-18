"""Interface of the storage."""

from abc import ABC, abstractmethod


class Storage(ABC):
    """Storage of values by keys."""

    @abstractmethod
    async def read(self, key: str) -> str:
        """Return the value of the key."""
