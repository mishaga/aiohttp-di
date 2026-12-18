"""Tests of the view."""

from aiohttp import web
from aiohttp.test_utils import make_mocked_request
from pytest_aiohttp import AiohttpClient

from aiohttp_di import provide
from examples.testing import UsersRepository, UserView

from .fake_users_repository import FakeUsersRepository


async def test_user_view(aiohttp_client: AiohttpClient) -> None:
    """The view returns the name from the fake repository."""
    app = web.Application()
    app.add_routes([web.view("/user", UserView)])
    provide(app, UsersRepository, instance=FakeUsersRepository())
    client = await aiohttp_client(app)

    response = await client.get("/user")

    assert await response.text() == "Alice"


async def test_user_view_without_application() -> None:
    """The view is created directly, dependencies are passed explicitly."""
    view = UserView(make_mocked_request("GET", "/user"), FakeUsersRepository())

    response = await view.get()

    assert response.text == "Alice"
