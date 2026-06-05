"""
tests/test_pos_system.py — Unit tests for Sari-Sari Offline POS System.

Demonstrates isolation: business logic is tested without real files,
real console I/O, or any internet connection (pure in-memory fakes).
"""
import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.product import Product
from services.sales_transaction import SalesTransaction
from services.inventory_system import InventorySystem
from services.report_generator import ReportGenerator
from output.output_writer import OutputWriter


# ── Fake / Stub implementations (no real I/O) ─────────────────────────────────

class FakeWriter(OutputWriter):
    """Captures all written lines in memory — no console output."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def write(self, message: str) -> None:
        self.lines.append(message)

    def write_line(self, message: str = "") -> None:
        self.lines.append(message)
        self.lines.append("")

    def contains(self, text: str) -> bool:
        return any(text in line for line in self.lines)


# ── Test 1: Product encapsulation & validation ────────────────────────────────

class TestProduct:
    def test_price_setter_rejects_negative(self):
        """Setter must raise ValueError for negative prices."""
        p = Product("Test Item", 10.0, 5)
        with pytest.raises(ValueError):
            p.price = -1.0

    def test_stock_setter_rejects_negative(self):
        """Setter must raise ValueError for negative stock."""
        p = Product("Test Item", 10.0, 5)
        with pytest.raises(ValueError):
            p.stock = -3

    def test_update_stock_reduces_correctly(self):
        """update_stock() should decrease stock by the given quantity."""
        p = Product("Sardines", 18.0, 10)
        p.update_stock(3)
        assert p.stock == 7

    def test_update_stock_raises_when_insufficient(self):
        """update_stock() must raise ValueError when requested qty > stock."""
        p = Product("Noodles", 15.0, 2)
        with pytest.raises(ValueError):
            p.update_stock(5)

    def test_get_details_contains_name(self):
        """get_details() should include the product name."""
        p = Product("Biscuits", 10.0, 50)
        assert "Biscuits" in p.get_details()


# ── Test 2: SalesTransaction logic ────────────────────────────────────────────

class TestSalesTransaction:
    def test_calculate_total_is_correct(self):
        """Total = sum(price × qty) for all added items."""
        txn = SalesTransaction()
        txn.add_item(Product("Item A", 20.0, 10), 2)   # 40.00
        txn.add_item(Product("Item B", 15.0, 10), 3)   # 45.00
        assert txn.calculate_total() == pytest.approx(85.0)

    def test_finalized_transaction_is_immutable(self):
        """Adding items to a finalized transaction must raise RuntimeError."""
        txn = SalesTransaction()
        txn.add_item(Product("Item A", 10.0, 5), 1)
        txn.finalize()
        with pytest.raises(RuntimeError):
            txn.add_item(Product("Item B", 5.0, 5), 1)

    def test_zero_quantity_raises_value_error(self):
        """add_item() with qty=0 must raise ValueError."""
        txn = SalesTransaction()
        with pytest.raises(ValueError):
            txn.add_item(Product("Item A", 10.0, 5), 0)

    def test_get_summary_contains_total(self):
        """get_summary() should print the grand total."""
        txn = SalesTransaction()
        txn.add_item(Product("Softdrinks", 20.0, 10), 1)
        summary = txn.get_summary()
        assert "20.00" in summary
        assert "TOTAL" in summary


# ── Test 3: InventorySystem ───────────────────────────────────────────────────

class TestInventorySystem:
    def test_add_product_increases_count(self):
        """Adding a new product should increase the product count by 1."""
        inv = InventorySystem()
        before = inv.product_count
        inv.add_product("New Item", 25.0, 10)
        assert inv.product_count == before + 1

    def test_duplicate_add_returns_error_message(self):
        """Adding a product that already exists should return an error string."""
        inv = InventorySystem()
        inv.add_product("Unique Item", 5.0, 10)
        result = inv.add_product("Unique Item", 5.0, 10)
        assert "already exists" in result.lower()

    def test_find_product_is_case_insensitive(self):
        """find_product() should match regardless of letter case."""
        inv = InventorySystem()
        inv.add_product("ColdDrink", 20.0, 5)
        assert inv.find_product("colddrink") is not None
        assert inv.find_product("COLDDRINK") is not None

    def test_find_missing_product_returns_none(self):
        """find_product() must return None for products not in the system."""
        inv = InventorySystem()
        assert inv.find_product("does_not_exist_xyz") is None

    def test_update_product_changes_price(self):
        """update_product() should change the price of an existing product."""
        inv = InventorySystem()
        inv.add_product("Juice", 30.0, 20)
        inv.update_product("Juice", 35.0, 20)
        product = inv.find_product("Juice")
        assert product is not None
        assert product.price == pytest.approx(35.0)


# ── Test 4: ReportGenerator with fake writer (isolation test) ─────────────────

class TestReportGenerator:
    def test_empty_report_says_no_transactions(self):
        """Report with zero transactions should mention 'No transactions'."""
        fake_writer = FakeWriter()
        reporter = ReportGenerator(fake_writer)
        reporter.generate_report()
        assert fake_writer.contains("No transactions")

    def test_grand_total_accumulates_correctly(self):
        """grand_total property must equal sum of all recorded transactions."""
        fake_writer = FakeWriter()
        reporter = ReportGenerator(fake_writer)

        txn1 = SalesTransaction()
        txn1.add_item(Product("A", 10.0, 5), 2)   # 20.00
        txn1.finalize()

        txn2 = SalesTransaction()
        txn2.add_item(Product("B", 15.0, 5), 1)   # 15.00
        txn2.finalize()

        reporter.record(txn1)
        reporter.record(txn2)
        assert reporter.grand_total == pytest.approx(35.0)

    def test_transaction_count_is_correct(self):
        """transaction_count must match the number of recorded transactions."""
        fake_writer = FakeWriter()
        reporter = ReportGenerator(fake_writer)
        for _ in range(3):
            txn = SalesTransaction()
            txn.add_item(Product("Item", 10.0, 100), 1)
            txn.finalize()
            reporter.record(txn)
        assert reporter.transaction_count == 3
