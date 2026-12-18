"""Dependency of the admin application."""


class ReportService:
    """Builds reports."""

    def build(self, visits: int) -> str:
        """Return the text of the report."""
        return f"Total visits: {visits}"
