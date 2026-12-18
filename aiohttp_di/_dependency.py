"""Description of a single dependency."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True, kw_only=True)
class Dependency:
    """A parameter of the factory which has to be injected."""

    name: str
    annotation: Any
    has_default: bool
    default: Any
    positional_only: bool
