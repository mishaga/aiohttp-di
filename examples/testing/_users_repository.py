"""Storage of users."""


class UsersRepository:
    """Keeps users in the database."""

    async def get_name(self) -> str:
        """Return the name of the user."""
        raise NotImplementedError  # a query to the database
