"""Service of the example."""


class GreetingService:
    """Knows how to greet people."""

    def greet(self, name: str) -> str:
        """Return the greeting."""
        return f"Hello, {name}!"
