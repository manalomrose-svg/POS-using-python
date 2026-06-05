"""
services/pos_system.py — Main application controller.

Dependency Injection: All collaborators (reader, writer, inventory, reporter)
                      are passed via __init__. POSSystem never imports
                      ConsoleInput/FileInput/ConsoleWriter directly.
Loose Coupling:       Works with any InputReader and any OutputWriter.
"""
from input.input_reader import InputReader
from output.output_writer import OutputWriter
from services.inventory_system import InventorySystem
from services.report_generator import ReportGenerator
from services.sales_transaction import SalesTransaction


class POSSystem:
    """
    Orchestrates the Sari-Sari Offline POS application.

    Accepts any InputReader and OutputWriter — fulfilling both the
    'Input Swap' and 'Output Swap' polymorphism requirements.
    """


    ""

    "Slide 6"
    def __init__(
        self,
        reader: InputReader,
        writer: OutputWriter,
        inventory: InventorySystem,
        reporter: ReportGenerator,
    ) -> None:
        # Dependency Injection — no concrete classes created here
        self._reader: InputReader = reader
        self._writer: OutputWriter = writer
        self._inventory: InventorySystem = inventory
        self._reporter: ReportGenerator = reporter

    # ── public entry point ─────────────────────────────────────────────
    def run(self) -> None:
        """Start the POS main loop."""
        self._print_banner()
        while True:
            command = self._prompt_menu()
            if command == "1":
                self._handle_view_inventory()
            elif command == "2":
                self._handle_add_product()
            elif command == "3":
                self._handle_new_sale()
            elif command == "4":
                self._handle_report()
            elif command == "5":
                self._handle_save_report()
            elif command == "0":
                self._writer.write("Thank you for using Sari-Sari POS. Goodbye!")
                break
            else:
                self._writer.write(f"Unknown command: '{command}'. Please try again.")

    # ── private helpers ────────────────────────────────────────────────
    def _print_banner(self) -> None:
        self._writer.write("=" * 44)
        self._writer.write("   SARI-SARI OFFLINE POS SYSTEM  v1.0")
        self._writer.write("=" * 44)

    def _prompt_menu(self) -> str:
        self._writer.write("")
        self._writer.write("MENU")
        self._writer.write("  [1] View Inventory")
        self._writer.write("  [2] Add Product")
        self._writer.write("  [3] New Sale Transaction")
        self._writer.write("  [4] View Sales Report")
        self._writer.write("  [5] Save Sales Report to File")
        self._writer.write("  [0] Exit")
        return self._reader.read_line("Select: ").strip()

    def _handle_view_inventory(self) -> None:
        self._writer.write("\n--- PRODUCT INVENTORY ---")
        for line in self._inventory.view_products():
            self._writer.write(line)

    def _handle_add_product(self) -> None:
        self._writer.write("\n--- ADD PRODUCT ---")
        name = self._reader.read_line("Product name  : ").strip()
        if not name:
            self._writer.write("Cancelled.")
            return
        try:
            price = float(self._reader.read_line("Price (PHP)   : ").strip())
            stock = int(self._reader.read_line("Stock quantity: ").strip())
        except ValueError:
            self._writer.write("Invalid price or stock value. Cancelled.")
            return
        self._writer.write(self._inventory.add_product(name, price, stock))

    def _handle_new_sale(self) -> None:
        self._writer.write("\n--- NEW SALE ---")
        txn = SalesTransaction()
        while True:
            product_name = self._reader.read_line(
                "Product name (or DONE to finish): "
            ).strip()
            if product_name.upper() == "DONE" or product_name == "":
                break
            product = self._inventory.find_product(product_name)
            if product is None:
                self._writer.write(f"  '{product_name}' not found in inventory.")
                continue
            try:
                qty = int(self._reader.read_line("  Quantity: ").strip())
            except ValueError:
                self._writer.write("  Invalid quantity. Skipping.")
                continue
            try:
                txn.add_item(product, qty)
                self._writer.write(
                    f"  Added: {product.name} x{qty}  "
                    f"(PHP {product.price * qty:.2f})"
                )
            except ValueError as exc:
                self._writer.write(f"  Error: {exc}")

        if txn.item_count == 0:
            self._writer.write("No items added. Transaction cancelled.")
            return

        txn.finalize()
        self._reporter.record(txn)
        self._writer.write(txn.get_summary())

    def _handle_report(self) -> None:
        self._writer.write("")
        self._reporter.generate_report()

    def _handle_save_report(self) -> None:
        self._writer.write(self._reporter.save_report())
