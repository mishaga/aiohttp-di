"""Service which is created by `functools.partial`."""


class RequestsLimiter:
    """Limits the total number of requests."""

    def __init__(self, limit: int) -> None:
        """Save the limit, it can not be injected because `int` is not a dependency."""
        self.__remaining = limit

    def acquire(self) -> bool:
        """Count one more request, return `False` if the limit is exceeded."""
        if self.__remaining == 0:
            return False
        self.__remaining -= 1
        return True
