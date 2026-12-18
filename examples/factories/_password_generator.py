"""Service which is created by the function."""

import secrets
import string


class PasswordGenerator:
    """Generates random passwords."""

    def __init__(self, length: int) -> None:
        """Save the length, it can not be injected because `int` is not a dependency."""
        self.__length = length

    def generate(self) -> str:
        """Return a new password."""
        return "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(self.__length))
