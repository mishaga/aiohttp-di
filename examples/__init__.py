"""Examples of usage.

Run any of them from the root of the repository:

    uv run -m examples.basic
    uv run -m examples.factories
    uv run -m examples.interfaces
    uv run -m examples.nested_dependencies
    uv run -m examples.resources
    uv run -m examples.sub_apps

    uv run pytest examples/testing
"""

from ._print_commands import print_commands

__all__ = ("print_commands",)
