"""Model of the user."""

from dataclasses import dataclass


@dataclass(slots=True, kw_only=True)
class User:
    """User of the application."""

    id: int
    name: str
    chat_id: int
