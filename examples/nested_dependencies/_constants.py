"""Constants of the example."""

import logging
from typing import Final

LOGGER: Final[logging.Logger] = logging.getLogger("examples.nested_dependencies")

CURL_COMMANDS: Final[tuple[str, ...]] = (
    "curl http://localhost:8080/users/1",
    """curl -X PATCH http://localhost:8080/users/1 --json '{"name": "Bob"}'""",
)
