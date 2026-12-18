"""Hint which is shown before an example starts."""

from collections.abc import Iterable


def print_commands(commands: Iterable[str]) -> None:
    """Print commands which send requests to the example."""
    print("#")
    print("# Try the example:")
    for command in commands:
        print(f"#     {command}")
    print("#")
