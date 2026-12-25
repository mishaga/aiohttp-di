"""Tests of views which receive dependencies in `__init__`."""

import sys

import pytest
from aiohttp import web
from aiohttp.test_utils import make_mocked_request
from pytest_aiohttp import AiohttpClient

from aiohttp_di import MissingDependencyError, UnresolvedAnnotationError, provide

from .postponed_views import PostponedView
from .services import NotificationService, TelegramClient, UsersRepository
from .views import ChildUserView, OptionalView, PlainView, UnhashableView, UserView, VariadicView


async def test_missing_dependency_of_view() -> None:
    """The error is raised when aiohttp creates the view."""
    request = make_mocked_request("GET", "/users", app=web.Application())

    with pytest.raises(MissingDependencyError, match="`notification_service` into UserView: NotificationService"):
        UserView(request)  # type: ignore[call-arg]


async def test_view_with_explicit_arguments() -> None:
    """Explicit arguments are passed as is, nothing is looked up in applications."""
    request = make_mocked_request("GET", "/users", app=web.Application())
    telegram_client = TelegramClient()
    notification_service = NotificationService(telegram_client, UsersRepository())

    view = UserView(request, notification_service, telegram_client=telegram_client)

    assert view.notification_service is notification_service
    assert view.telegram_client is telegram_client


async def test_view_with_request_passed_by_name() -> None:
    """The request may be passed by its name, like to the ordinary view."""
    request = make_mocked_request("GET", "/users", app=web.Application())
    telegram_client = TelegramClient()
    notification_service = NotificationService(telegram_client, UsersRepository())

    view = UserView(request=request, notification_service=notification_service, telegram_client=telegram_client)

    assert view.request is request
    assert view.notification_service is notification_service


async def test_child_view(aiohttp_client: AiohttpClient) -> None:
    """The subclass receives dependencies described in its own `__init__`."""
    app = web.Application()
    app.add_routes([web.view("/users", ChildUserView)])
    for cls in (NotificationService, TelegramClient, UsersRepository):
        provide(app, cls, factory=cls)
    client = await aiohttp_client(app)

    response = await client.get("/users")

    assert await response.json() == {"same_repository": True}


async def test_view_with_default_values(aiohttp_client: AiohttpClient) -> None:
    """Default values are used for classes which are not provided, positional-only parameters are injected too."""
    app = web.Application()
    app.add_routes([web.view("/optional", OptionalView)])
    provide(app, UsersRepository, factory=UsersRepository)
    client = await aiohttp_client(app)

    response = await client.get("/optional")

    assert await response.json() == {"telegram_client": False, "default_users_repository": False, "retries": 5}


async def test_view_with_unhashable_annotations() -> None:
    """Nothing can be provided for the annotation which is not hashable, so it is the ordinary missing dependency."""
    app = web.Application()
    provide(app, UsersRepository, factory=UsersRepository)
    request = make_mocked_request("GET", "/unhashable", app=app)

    with pytest.raises(MissingDependencyError, match=r"`timeout` into UnhashableView: .+ is not registered"):
        UnhashableView(request)  # type: ignore[call-arg]


async def test_view_without_init(aiohttp_client: AiohttpClient) -> None:
    """The view without its own `__init__` has no dependencies."""
    app = web.Application()
    app.add_routes([web.view("/plain", PlainView)])
    client = await aiohttp_client(app)

    response = await client.get("/plain")

    assert await response.text() == "/plain"


async def test_view_with_variadic_arguments(aiohttp_client: AiohttpClient) -> None:
    """The request goes to `*args`, so none of keyword-only parameters is mistaken for it."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/variadic", VariadicView)])
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/variadic")

    assert await response.json() == {"repository_id": id(repository)}


async def test_view_prefers_dependencies_of_its_own_application(aiohttp_client: AiohttpClient) -> None:
    """The class provided to the sub-application hides the one provided to the parent application."""
    root_repository, child_repository = UsersRepository(), UsersRepository()
    root, child = web.Application(), web.Application()
    child.add_routes([web.view("/variadic", VariadicView)])
    provide(root, UsersRepository, instance=root_repository)
    provide(child, UsersRepository, instance=child_repository)
    root.add_subapp("/child", child)
    client = await aiohttp_client(root)

    response = await client.get("/child/variadic")

    assert await response.json() == {"repository_id": id(child_repository)}


async def test_view_with_request_imported_for_type_checking(aiohttp_client: AiohttpClient) -> None:
    """The annotation of the request is not evaluated, so it may be imported only for type checkers."""
    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/postponed", PostponedView)])
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/postponed")

    assert await response.json() == {"repository_id": id(repository)}


@pytest.mark.skipif(sys.version_info < (3, 14), reason="annotations are evaluated lazily since Python 3.14")
async def test_view_with_deferred_annotations(aiohttp_client: AiohttpClient) -> None:
    """Annotations which are not strings are evaluated only for parameters which are injected too."""
    from .deferred_views import (  # noqa: PLC0415  it can not be imported earlier
        DeferredChickenView,
        DeferredQuotedView,
        DeferredView,
    )

    repository = UsersRepository()
    app = web.Application()
    app.add_routes([web.view("/deferred", DeferredView), web.view("/quoted", DeferredQuotedView)])
    provide(app, UsersRepository, instance=repository)
    client = await aiohttp_client(app)

    response = await client.get("/deferred")
    quoted_response = await client.get("/quoted")

    assert await response.json() == {"repository_id": id(repository)}
    assert await quoted_response.json() == {"repository_id": id(repository)}  # string annotations are evaluated too
    with pytest.raises(UnresolvedAnnotationError, match="`chickens` into DeferredChickenView: `Chicken` is not"):
        DeferredChickenView(make_mocked_request("GET", "/", app=app))  # type: ignore[call-arg]
