import os
from decimal import Decimal
from typing import Any

import duckdb

DB_PATH = os.environ.get(
    "DUCKDB_PATH",
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "dev.duckdb"),
)

_LEDGER_COLUMNS = ",\n    ".join(
    [
        "invoice_id",
        "invoice_number",
        "customer_id",
        "customer_name",
        "customer_email",
        "issue_date",
        "due_date",
        "line_item_count",
        "subtotal",
        "tax_amount",
        "total_amount",
        "total_paid",
        "balance_due",
        "payment_count",
        "last_payment_date",
        "status",
        "notes",
        "created_at",
        "updated_at",
    ]
)

_LEDGER_QUERY = f"""
SELECT
    {_LEDGER_COLUMNS}
FROM marts.mart_invoice_ledger
ORDER BY issue_date DESC, invoice_number DESC
"""


def get_connection() -> duckdb.DuckDBPyConnection:
    return duckdb.connect(database=DB_PATH, read_only=True)


def fetch_invoice_ledger() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        cursor = conn.execute(_LEDGER_QUERY)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        return [
            _normalize_row(dict(zip(columns, row)))
            for row in rows
        ]
    finally:
        conn.close()


def _normalize_row(row: dict[str, Any]) -> dict[str, Any]:
    return {
        key: float(value) if isinstance(value, Decimal) else value
        for key, value in row.items()
    }
