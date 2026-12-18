"""Settings of the application."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Settings:
    """Settings which are known before the application starts."""

    password_length: int
