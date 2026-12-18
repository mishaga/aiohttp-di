"""Creation of the application."""

from aiohttp import web

from aiohttp_di import provide, validate_views

from ._notification_service import NotificationService
from ._telegram_client import TelegramClient
from ._user_view import UserView
from ._users_repository import UsersRepository


def create_app() -> web.Application:
    """Create the application with all its routes and dependencies."""
    app = web.Application()
    app.add_routes([web.view(r"/users/{user_id:\d+}", UserView)])

    # the order does not matter: the service is provided before its own dependencies
    provide(app, NotificationService, factory=NotificationService)
    provide(app, TelegramClient, factory=TelegramClient)
    provide(app, UsersRepository, factory=UsersRepository)
    validate_views(app)  # fail right away if a view depends on a class which is not provided

    return app
