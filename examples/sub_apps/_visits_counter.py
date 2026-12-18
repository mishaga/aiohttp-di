"""Dependency of the root application."""


class VisitsCounter:
    """Counts visits of the site."""

    def __init__(self) -> None:
        """Start from zero."""
        self.value = 0

    def increment(self) -> None:
        """Count one more visit."""
        self.value += 1
