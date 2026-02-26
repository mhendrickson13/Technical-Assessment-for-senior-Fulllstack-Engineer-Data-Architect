from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class InvoiceLedgerEntry(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    invoice_id: str
    invoice_number: str
    customer_id: str
    customer_name: str
    customer_email: str
    issue_date: date
    due_date: date
    line_item_count: int = Field(ge=0)
    subtotal: float = Field(ge=0)
    tax_amount: float = Field(ge=0)
    total_amount: float = Field(ge=0)
    total_paid: float = Field(ge=0)
    balance_due: float
    payment_count: int = Field(ge=0)
    last_payment_date: Optional[date] = None
    status: Literal["paid", "pending", "overdue", "cancelled"]
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class InvoiceLedgerResponse(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    data: list[InvoiceLedgerEntry]
    count: int = Field(ge=0)
