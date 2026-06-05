"""
services/product.py — Domain model for a single product.

Encapsulation: All fields are private (_name, _price, _stock).
               Public access is only through @property getters/setters
               with validation logic hidden inside.
"""


class Product:
    """Represents a single product in the store inventory."""

    def __init__(self, name: str, price: float, stock: int) -> None:
        self._name: str = name
        self._price: float = 0.0
        self._stock: int = 0
        # Use setters so validation runs at construction time too
        self.price = price
        self.stock = stock

    # ── name ──────────────────────────────────────────────────────────
    @property
    def name(self) -> str:
        return self._name

    # ── price ─────────────────────────────────────────────────────────
    @property
    def price(self) -> float:
        return self._price


    "No outside code can set _price directly."
    # Validation happens here.
    @price.setter
    def price(self, value: float) -> None:
        if value < 0:
            raise ValueError("Price cannot be negative.")
        self._price = round(float(value), 2)

    # ── stock ─────────────────────────────────────────────────────────
    @property
    def stock(self) -> int:
        return self._stock

    @stock.setter
    def stock(self, value: int) -> None:
        if value < 0:
            raise ValueError("Stock cannot be negative.")
        self._stock = int(value)

    # ── helpers ───────────────────────────────────────────────────────
    def update_stock(self, quantity: int) -> None:
        """Reduce stock by *quantity*. Raises ValueError if insufficient."""
        if quantity > self._stock:
            raise ValueError(
                f"Not enough stock for '{self._name}'. "
                f"Available: {self._stock}, Requested: {quantity}"
            )
        self._stock -= quantity

    def get_details(self) -> str:
        """Return a formatted one-line summary of this product."""
        return (
            f"  {self._name:<20} "
            f"PHP {self._price:>8.2f}   "
            f"Stock: {self._stock}"
        )

    def __repr__(self) -> str:
        return f"Product(name={self._name!r}, price={self._price}, stock={self._stock})"
