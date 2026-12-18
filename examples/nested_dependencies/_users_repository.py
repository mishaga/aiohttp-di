"""Storage of users."""

from ._user import User


class UsersRepository:
    """Keeps users in memory."""

    def __init__(self) -> None:
        """Create the storage with the only user."""
        self.__users = {1: User(id=1, name="Alice", chat_id=100)}

    async def get(self, user_id: int) -> User | None:
        """Return the user if they exist."""
        return self.__users.get(user_id)

    async def rename(self, user_id: int, name: str) -> None:
        """Change the name of the user."""
        self.__users[user_id].name = name
