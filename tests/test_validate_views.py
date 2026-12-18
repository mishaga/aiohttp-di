"""Tests of the check of view dependencies."""

import pytest
from aiohttp import web

from aiohttp_di import MissingDependencyError, UnresolvedAnnotationError, provide, validate_views

from .postponed_views import OptionalChickenView, PostponedView, QualifiedChickenView
from .services import NotificationService, TelegramClient, UsersRepository
from .views import ChickenView, OptionalView, OrdinaryView, PlainView, UserView, handler


def test_valid_views() -> None:
    """Views may use dependencies of parent applications, other handlers are skipped."""
    root, child, domain = web.Application(), web.Application(), web.Application()
    root.add_routes([web.view("/ordinary", OrdinaryView), web.get("/handler", handler), web.view("/plain", PlainView)])
    child.add_routes([web.view("/users", UserView)])
    domain.add_routes([web.view("/optional", OptionalView)])
    provide(root, NotificationService, factory=NotificationService)
    provide(child, TelegramClient, factory=TelegramClient)
    root.add_subapp("/child", child)
    root.add_domain("example.com", domain)

    validate_views(root)


def test_dependency_of_sub_application() -> None:
    """The view can not use dependencies of its sub-applications."""
    root, child = web.Application(), web.Application()
    root.add_routes([web.view("/users", UserView)])
    provide(root, NotificationService, factory=NotificationService)
    provide(child, TelegramClient, factory=TelegramClient)
    root.add_subapp("/child", child)

    with pytest.raises(MissingDependencyError, match="`telegram_client` into UserView: TelegramClient"):
        validate_views(root)


def test_missing_dependency_in_domain_sub_application() -> None:
    """Domain sub-applications are checked too."""
    root, domain = web.Application(), web.Application()
    domain.add_routes([web.view("/users", UserView)])
    provide(domain, TelegramClient, factory=TelegramClient)
    root.add_domain("example.com", domain)

    with pytest.raises(MissingDependencyError, match="`notification_service` into UserView: NotificationService"):
        validate_views(root)


def test_unresolved_annotation_of_view() -> None:
    """Classes imported only for type checkers can not be injected, the message names the view."""
    app = web.Application()
    app.add_routes([web.view("/chicken", ChickenView)])

    with pytest.raises(UnresolvedAnnotationError, match="`chicken` into ChickenView: `Chicken` is not defined"):
        validate_views(app)


@pytest.mark.parametrize(
    ("view", "unresolved_name"),
    [
        (OptionalChickenView, "Chicken"),  # the default value is used only if the class is not provided
        (QualifiedChickenView, "services.Chicken"),
    ],
)
def test_unresolved_annotation_of_postponed_view(view: type[web.View], unresolved_name: str) -> None:
    """Annotations which are strings are checked only for parameters which are injected."""
    app = web.Application()
    app.add_routes([web.view("/chicken", view)])

    with pytest.raises(UnresolvedAnnotationError, match=f"`chicken` into {view.__name__}: `{unresolved_name}` is not"):
        validate_views(app)


def test_request_imported_for_type_checking() -> None:
    """The annotation of the request is not evaluated, as the request is not injected."""
    app = web.Application()
    app.add_routes([web.view("/postponed", PostponedView)])
    provide(app, UsersRepository, factory=UsersRepository)

    validate_views(app)


async def test_dependencies_are_not_created() -> None:
    """The check does not call factories, they are called only on startup."""
    app = web.Application()
    app.add_routes([web.view("/users", UserView)])
    provide(app, NotificationService, factory=NotificationService)
    provide(app, TelegramClient, factory=TelegramClient)

    validate_views(app)  # `TelegramClient` would fail without the running event loop
