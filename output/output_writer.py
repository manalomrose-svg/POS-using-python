"""
output/output_writer.py — Abstract base class (interface) for all output targets.

Polymorphism: POSSystem depends only on this interface; swap ConsoleWriter
              for a LogFileWriter at any time without touching business logic.
"""
from abc import ABC, abstractmethod


class OutputWriter(ABC):
    """Abstract interface for writing messages."""

    @abstractmethod
    def write(self, message: str) -> None:
        """Write a single message."""

    @abstractmethod
    def write_line(self, message: str = "") -> None:
        """Write a message followed by a blank line separator."""
