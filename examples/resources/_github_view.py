"""View of the example."""

from aiohttp import web

from aiohttp_di import InjectableView

from ._github_client import GithubClient


class GithubView(InjectableView):
    """View which depends on the client."""

    def __init__(
        self,
        request: web.Request,
        github_client: GithubClient,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__github_client = github_client

    async def get(self) -> web.Response:
        """Return the status of GitHub API."""
        return web.json_response({"status": await self.__github_client.get_status()})
