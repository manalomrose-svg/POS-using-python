"""
input/console_input.py — Live keyboard input reader.

Polymorphism: Implements InputReader; can be swapped with FileInput
              without changing POSSystem.
"""
from input.input_reader import InputReader


class ConsoleInput(InputReader):
    """Reads commands interactively from the keyboard (stdin)."""

    def read_line(self, prompt: str = "") -> str:
        try:
            return input(prompt)
        except EOFError:
            return ""

    def is_interactive(self) -> bool:
        return True
