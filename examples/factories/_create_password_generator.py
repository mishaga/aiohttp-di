"""Factory of the password generator."""

from ._password_generator import PasswordGenerator
from ._settings import Settings


def create_password_generator(settings: Settings) -> PasswordGenerator:
    """Create the generator, settings are injected in the same way as in `__init__` of classes."""
    return PasswordGenerator(length=settings.password_length)
