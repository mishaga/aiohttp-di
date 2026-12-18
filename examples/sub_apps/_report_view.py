"""View of the admin application."""

from aiohttp import web

from aiohttp_di import InjectableView

from ._report_service import ReportService
from ._visits_counter import VisitsCounter


class ReportView(InjectableView):
    """View which depends on classes provided to different applications."""

    def __init__(
        self,
        request: web.Request,
        report_service: ReportService,
        visits_counter: VisitsCounter,
    ) -> None:
        """Save dependencies, they are injected by annotations."""
        super().__init__(request)
        self.__report_service = report_service
        self.__visits_counter = visits_counter

    async def get(self) -> web.Response:
        """Return the report."""
        return web.Response(text=self.__report_service.build(self.__visits_counter.value))
