"""Fake storage of users."""

from examples.testing import UsersRepository


class FakeUsersRepository(UsersRepository):
    """Returns the user without the database."""

    async def get_name(self) -> str:
        """Return the name of the user."""
        return "Alice"
