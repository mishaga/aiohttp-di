"""Fake dependencies in tests.

`UsersRepository` goes to the database, so tests provide `FakeUsersRepository` instead of it.
`UserView` does not know that the repository is fake.

    uv run pytest examples/testing
"""

from ._user_view import UserView
from ._users_repository import UsersRepository

__all__ = (
    "UserView",
    "UsersRepository",
)
