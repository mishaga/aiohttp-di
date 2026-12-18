"""Client of the external service."""

from ._constants import LOGGER


class TelegramClient:
    """Writes messages to the log instead of sending them."""

    async def send_message(self, chat_id: int, text: str) -> None:
        """Send the message to the chat."""
        LOGGER.info("Message to the chat %d: %s", chat_id, text)
