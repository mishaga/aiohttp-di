"""Check of dependencies of all views."""

from aiohttp import web

from ._validate_app_views import validate_app_views


def validate_views(app: web.Application, /) -> None:
    """Check that dependencies of all views of the application and of its sub-applications are provided.

    Call it for the root application when all routes, sub-applications and dependencies are added, e.g. at the end of
    the function which creates the application. Without it the error is raised only when the view gets the request.
    It does not create any dependency, so it can be called before the application starts.

    Raises:
        MissingDependencyError: A dependency of the view is provided neither to its application nor to the parent ones.
        UnresolvedAnnotationError: An annotation of the view refers to a name which does not exist at runtime.
    """
    validate_app_views((app,))
