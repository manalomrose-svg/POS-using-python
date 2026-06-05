"""
main.py — Sari-Sari Offline POS System
Entry point demonstrating Dependency Injection.

Run:
    python main.py            → interactive console mode
    python main.py --file     → file-driven mode (reads from data/commands.txt)
"""
import sys
import os

# Ensure project root is on the path regardless of working directory
sys.path.insert(0, os.path.dirname(__file__))

from input.console_input import ConsoleInput
from input.file_input import FileInput
from output.console_writer import ConsoleWriter
from services.inventory_system import InventorySystem
from services.report_generator import ReportGenerator
from services.pos_system import POSSystem

"the ONLY place where the concrete class is chosen."
def build_pos(use_file: bool = False) -> POSSystem:
    """
    Compose the application using Dependency Injection.
    Swap ConsoleInput ↔ FileInput without touching any business logic.
    """
    writer = ConsoleWriter()

    if use_file:
        commands_path = os.path.join(os.path.dirname(__file__), "data", "commands.txt")
        reader = FileInput(commands_path)
        writer.write(f"[i] File-driven mode: reading commands from '{commands_path}'")
    else:
        reader = ConsoleInput()

    inventory = InventorySystem()
    reporter = ReportGenerator(writer)
    "it does NOT care which one."
    return POSSystem(reader, writer, inventory, reporter)


def main() -> None:
    use_file = "--file" in sys.argv

    "the ONLY place where the concrete class is chosen."
    pos = build_pos(use_file)
    try:
        pos.run()
    except (KeyboardInterrupt, EOFError):
        print("\n\nSession ended. Goodbye!")
    except SystemExit:
        pass


if __name__ == "__main__":
    main()
