"""
output/console_writer.py — Writes messages to the terminal (stdout).

Polymorphism: Implements OutputWriter; interchangeable with LogFileWriter.
"""
from output.output_writer import OutputWriter


class ConsoleWriter(OutputWriter):
    """Prints all output directly to the terminal."""

    def write(self, message: str) -> None:
        print(message)

    def write_line(self, message: str = "") -> None:
        print(message)
        print()
