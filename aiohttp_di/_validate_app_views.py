"""Check of views of the single application."""

from collections.abc import Sequence

from aiohttp import web

from ._exceptions import MissingDependencyError
from ._find_container import find_container
from ._get_view_dependencies import get_view_dependencies
from ._injectable_view import InjectableView


def validate_app_views(apps: Sequence[web.Application]) -> None:
    """Check views of the last application and of its sub-applications.

    Args:
        apps: The application to check and its parents, the root one goes first.
    """
    for resource in apps[-1].router.resources():
        if isinstance(resource, web.PrefixedSubAppResource):  # domain sub-applications are its subclass too
            validate_app_views((*apps, resource.get_info()["app"]))
            continue
        for route in resource:
            view = route.handler
            if not isinstance(view, type) or not issubclass(view, InjectableView):
                continue
            for dependency in get_view_dependencies(view):
                if not dependency.has_default and find_container(apps, dependency.annotation) is None:
                    raise MissingDependencyError(view, dependency.name, dependency.annotation)
