"""Constants of the example."""

from typing import Final

CURL_COMMANDS: Final[tuple[str, ...]] = (
    "curl http://localhost:8080/site/visit",
    "curl http://localhost:8080/admin/report",
)
