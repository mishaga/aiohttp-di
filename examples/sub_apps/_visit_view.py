"""View of the site application."""

from aiohttp import web

from aiohttp_di import InjectableView

from ._visits_counter import VisitsCounter


class VisitView(InjectableView):
    """View which depends on the class provided to the root application."""

    def __init__(
        self,
        request: web.Request,
        visits_counter: VisitsCounter,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__visits_counter = visits_counter

    async def get(self) -> web.Response:
        """Count the visit."""
        self.__visits_counter.increment()
        return web.Response(text="Welcome!")
