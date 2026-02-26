from datetime import date, datetime

import pytest
from pydantic import ValidationError

from backend.app.schemas import InvoiceLedgerEntry, InvoiceLedgerResponse


def _valid_entry_data() -> dict:
    return {
        "invoice_id": "INV-001",
        "invoice_number": "INV-2024-0001",
        "customer_id": "CUST-001",
        "customer_name": "Acme Corporation",
        "customer_email": "billing@acme.com",
        "issue_date": date(2024, 3, 1),
        "due_date": date(2024, 3, 31),
        "line_item_count": 2,
        "subtotal": 6350.00,
        "tax_amount": 480.00,
        "total_amount": 6830.00,
        "total_paid": 6830.00,
        "balance_due": 0.00,
        "payment_count": 1,
        "last_payment_date": date(2024, 3, 28),
        "status": "paid",
        "notes": "Net 30 terms",
        "created_at": datetime(2024, 3, 1, 9, 0, 0),
        "updated_at": datetime(2024, 3, 28, 14, 30, 0),
    }


class TestInvoiceLedgerEntry:
    def test_valid_entry(self):
        entry = InvoiceLedgerEntry.model_validate(_valid_entry_data())
        assert entry.invoice_id == "INV-001"
        assert entry.total_amount == 6830.00

    def test_missing_required_field_raises(self):
        data = _valid_entry_data()
        del data["invoice_id"]
        with pytest.raises(ValidationError):
            InvoiceLedgerEntry.model_validate(data)

    def test_wrong_type_raises_strict_mode(self):
        data = _valid_entry_data()
        data["line_item_count"] = "two"  # Should be int
        with pytest.raises(ValidationError):
            InvoiceLedgerEntry.model_validate(data)

    def test_negative_subtotal_raises(self):
        data = _valid_entry_data()
        data["subtotal"] = -100.0
        with pytest.raises(ValidationError):
            InvoiceLedgerEntry.model_validate(data)

    def test_null_optional_fields_allowed(self):
        data = _valid_entry_data()
        data["last_payment_date"] = None
        data["notes"] = None
        entry = InvoiceLedgerEntry.model_validate(data)
        assert entry.last_payment_date is None
        assert entry.notes is None

    def test_frozen_model_cannot_be_mutated(self):
        entry = InvoiceLedgerEntry.model_validate(_valid_entry_data())
        with pytest.raises(ValidationError):
            entry.status = "overdue"


class TestInvoiceLedgerResponse:
    def test_valid_response_envelope(self):
        entry = InvoiceLedgerEntry.model_validate(_valid_entry_data())
        response = InvoiceLedgerResponse(data=[entry], count=1)
        assert response.count == 1
        assert len(response.data) == 1

    def test_empty_response(self):
        response = InvoiceLedgerResponse(data=[], count=0)
        assert response.count == 0
        assert response.data == []
