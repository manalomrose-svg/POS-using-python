"""
input/file_input.py — File-driven input reader.

Polymorphism: Implements InputReader; drop-in replacement for ConsoleInput.
Encapsulation: _lines and _index are private; only exposed via read_line().
"""
from input.input_reader import InputReader


class FileInput(InputReader):
    """Reads pre-written commands from a text file, one per line."""

    def __init__(self, filepath: str) -> None:
        self._filepath: str = filepath
        self._lines: list[str] = []
        self._index: int = 0
        self._load_file()

    # ── private helpers ────────────────────────────────────────────────
    def _load_file(self) -> None:
        """Load and parse the command file."""
        try:
            with open(self._filepath, "r", encoding="utf-8") as fh:
                self._lines = [line.rstrip("\n") for line in fh]
        except FileNotFoundError:
            self._lines = []

    # ── public interface ────────────────────────────────────────────────
    def read_line(self, prompt: str = "") -> str:
        if prompt:
            print(prompt, end="")          # echo the prompt so output is readable
        if self._index < len(self._lines):
            line = self._lines[self._index]
            self._index += 1
            print(line)                    # echo the command being "typed"
            return line
        return ""

    def is_interactive(self) -> bool:
        return False

    # ── properties ─────────────────────────────────────────────────────
    @property
    def filepath(self) -> str:
        return self._filepath

    @property
    def lines_remaining(self) -> int:
        return max(0, len(self._lines) - self._index)
