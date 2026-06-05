"""
services/sales_transaction.py — Represents one completed sale.

Encapsulation: _items list is private. External code calls add_item()
               and get_summary(); it never manipulates _items directly.
"""
from __future__ import annotations
from datetime import datetime
from services.product import Product


class SalesTransaction:
    """Records a single sales transaction (one customer checkout)."""

    def __init__(self) -> None:
        self._items: list[tuple[Product, int]] = []   # (product, qty)
        self._timestamp: datetime = datetime.now()
        self._finalized: bool = False

    # ── public API ─────────────────────────────────────────────────────
    def add_item(self, product: Product, quantity: int) -> None:
        """Add *quantity* units of *product* to this transaction."""
        if self._finalized:
            raise RuntimeError("Cannot modify a finalized transaction.")
        if quantity <= 0:
            raise ValueError("Quantity must be positive.")
        product.update_stock(quantity)          # reduces stock immediately
        self._items.append((product, quantity))

    def calculate_total(self) -> float:
        """Return the grand total for this transaction."""
        return round(sum(p.price * q for p, q in self._items), 2)

    def finalize(self) -> None:
        """Lock the transaction so no more items can be added."""
        self._finalized = True

    def get_summary(self) -> str:
        """Return a human-readable receipt string."""
        lines = [
            "=" * 40,
            "       TRANSACTION RECEIPT",
            f"  Date: {self._timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 40,
        ]
        for product, qty in self._items:
            subtotal = product.price * qty
            lines.append(
                f"  {product.name:<18} x{qty}  PHP {subtotal:>8.2f}"
            )
        lines.append("-" * 40)
        lines.append(f"  {'TOTAL':<26} PHP {self.calculate_total():>8.2f}")
        lines.append("=" * 40)
        return "\n".join(lines)

    # ── properties ─────────────────────────────────────────────────────
    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    @property
    def total(self) -> float:
        return self.calculate_total()

    @property
    def item_count(self) -> int:
        return len(self._items)
