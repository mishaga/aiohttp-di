"""Implementation of the storage."""

from ._storage import Storage


class MemoryStorage(Storage):
    """Storage which keeps values in memory."""

    async def read(self, key: str) -> str:
        """Return the value of the key."""
        return f"Value of {key}"
