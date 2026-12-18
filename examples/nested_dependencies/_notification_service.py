"""Service which depends on other classes."""

from ._telegram_client import TelegramClient
from ._users_repository import UsersRepository


class NotificationService:
    """Notifies users about changes."""

    def __init__(self, users_repository: UsersRepository, telegram_client: TelegramClient) -> None:
        """Save dependencies, they are injected by annotations."""
        self.__users_repository = users_repository
        self.__telegram_client = telegram_client

    async def notify_renamed(self, user_id: int) -> None:
        """Tell the user about their new name."""
        user = await self.__users_repository.get(user_id)
        if user is not None:
            await self.__telegram_client.send_message(user.chat_id, f"Your name is {user.name} now")
