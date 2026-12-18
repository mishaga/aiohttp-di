"""Entry point of the example."""

import logging

from aiohttp import web

from examples import print_commands

from ._constants import CURL_COMMANDS
from ._create_app import create_app

logging.basicConfig(level=logging.INFO)
print_commands(CURL_COMMANDS)

web.run_app(create_app())
