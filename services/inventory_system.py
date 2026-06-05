"""
services/inventory_system.py — Manages the product catalogue.

Encapsulation: _products dict is private. Callers use add_product(),
               find_product(), etc. — never the internal dict directly.
"""
from services.product import Product


class InventorySystem:
    """Stores and manages all products in the sari-sari store."""

    def __init__(self) -> None:
        self._products: dict[str, Product] = {}
        self._seed_defaults()

    # ── private helpers ────────────────────────────────────────────────
    def _seed_defaults(self) -> None:
        """Pre-load a handful of common sari-sari products."""
        defaults = [
            ("Softdrinks (330ml)", 20.0, 50),
            ("Instant Noodles",    15.0, 100),
            ("Biscuits (pack)",    10.0, 80),
            ("Canned Sardines",    18.0, 60),
            ("Bottled Water",      10.0, 75),
        ]
        for name, price, stock in defaults:
            self._products[name.lower()] = Product(name, price, stock)

    def _normalize(self, name: str) -> str:
        """Return a lowercase key for case-insensitive lookups."""
        return name.strip().lower()

    # ── public API ─────────────────────────────────────────────────────
    def add_product(self, name: str, price: float, stock: int) -> str:
        """Add a new product. Returns a status message."""
        key = self._normalize(name)
        if key in self._products:
            return f"Product '{name}' already exists. Use 'update' to change it."
        self._products[key] = Product(name.strip(), price, stock)
        return f"Product '{name}' added successfully."

    def update_product(self, name: str, price: float, stock: int) -> str:
        """Update price and stock of an existing product."""
        key = self._normalize(name)
        if key not in self._products:
            return f"Product '{name}' not found."
        self._products[key].price = price
        self._products[key].stock = stock
        return f"Product '{name}' updated."

    def find_product(self, name: str) -> Product | None:
        """Return the Product object for *name*, or None if not found."""
        return self._products.get(self._normalize(name))

    def view_products(self) -> list[str]:
        """Return a list of formatted detail strings for all products."""
        if not self._products:
            return ["  (no products in inventory)"]
        return [p.get_details() for p in self._products.values()]

    @property
    def product_count(self) -> int:
        return len(self._products)
