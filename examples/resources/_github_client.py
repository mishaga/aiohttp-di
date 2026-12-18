"""Client of GitHub."""

from aiohttp import ClientSession

from ._constants import GITHUB_URL


class GithubClient:
    """Makes requests to GitHub API."""

    def __init__(self, session: ClientSession) -> None:
        """Save the session which is created in the cleanup context."""
        self.__session = session

    async def get_status(self) -> int:
        """Return the status of the response of GitHub API."""
        async with self.__session.get(GITHUB_URL) as response:
            return response.status
