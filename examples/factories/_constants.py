"""Constants of the example."""

from typing import Final

CURL_COMMANDS: Final[tuple[str, ...]] = ("for i in 1 2 3 4; do curl http://localhost:8080/password; echo; done",)
