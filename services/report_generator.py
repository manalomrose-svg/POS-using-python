"""
services/report_generator.py — Generates and displays sales reports.

Loose Coupling: depends on OutputWriter interface, not on ConsoleWriter.
Encapsulation:  _transactions list is private; mutated only via record().
"""
from output.output_writer import OutputWriter
from services.sales_transaction import SalesTransaction


class ReportGenerator:
    """Collects all completed transactions and produces sales reports."""

    def __init__(self, writer: OutputWriter) -> None:
        self._writer: OutputWriter = writer
        self._transactions: list[SalesTransaction] = []

    # ── public API ─────────────────────────────────────────────────────
    def record(self, transaction: SalesTransaction) -> None:
        """Register a completed transaction for later reporting."""
        self._transactions.append(transaction)

    def generate_report(self) -> None:
        """Print a full sales summary to the injected OutputWriter."""
        self._writer.write("=" * 40)
        self._writer.write("         DAILY SALES REPORT")
        self._writer.write("=" * 40)

        if not self._transactions:
            self._writer.write("  No transactions recorded today.")
            self._writer.write("=" * 40)
            return

        grand_total = 0.0
        for idx, txn in enumerate(self._transactions, start=1):
            self._writer.write(
                f"  Transaction #{idx:02d}  "
                f"[{txn.timestamp.strftime('%H:%M:%S')}]  "
                f"PHP {txn.total:>8.2f}"
            )
            grand_total += txn.total

        self._writer.write("-" * 40)
        self._writer.write(f"  Total Transactions : {len(self._transactions)}")
        self._writer.write(f"  GRAND TOTAL REVENUE: PHP {grand_total:>8.2f}")
        self._writer.write("=" * 40)

    def save_report(self, filepath: str = "data/sales_report.txt") -> str:
        """Save the sales report to a text file. Returns status message."""
        lines = ["=" * 40, "         DAILY SALES REPORT", "=" * 40]
        if not self._transactions:
            lines.append("  No transactions recorded today.")
        else:
            grand_total = 0.0
            for idx, txn in enumerate(self._transactions, start=1):
                lines.append(
                    f"  Transaction #{idx:02d}  "
                    f"[{txn.timestamp.strftime('%H:%M:%S')}]  "
                    f"PHP {txn.total:>8.2f}"
                )
                grand_total += txn.total
            lines += [
                "-" * 40,
                f"  Total Transactions : {len(self._transactions)}",
                f"  GRAND TOTAL REVENUE: PHP {grand_total:>8.2f}",
            ]
        lines.append("=" * 40)

        try:
            with open(filepath, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines))
            return f"Report saved to '{filepath}'."
        except OSError as exc:
            return f"Could not save report: {exc}"

    # ── properties ─────────────────────────────────────────────────────
    @property
    def transaction_count(self) -> int:
        return len(self._transactions)

    @property
    def grand_total(self) -> float:
        return round(sum(t.total for t in self._transactions), 2)
