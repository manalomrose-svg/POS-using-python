"""
input/input_reader.py — Abstract base class (interface) for all input sources.

Polymorphism: Any concrete class implementing InputReader can be injected
into POSSystem without changing any core business logic.
"""
from abc import ABC, abstractmethod


class InputReader(ABC):
    """Abstract interface for reading user commands."""

    @abstractmethod
    def read_line(self, prompt: str = "") -> str:
        """Read a single line of input. Returns empty string on EOF."""

    @abstractmethod
    def is_interactive(self) -> bool:
        """Return True if the reader is a live console (affects UX prompts)."""
