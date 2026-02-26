import logging

from fastapi import APIRouter, HTTPException

from .database import fetch_invoice_ledger
from .schemas import InvoiceLedgerEntry, InvoiceLedgerResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["invoices"])


@router.get("/invoices", response_model=InvoiceLedgerResponse)
def list_invoices() -> InvoiceLedgerResponse:
    try:
        raw_rows = fetch_invoice_ledger()
    except Exception:
        logger.exception("Failed to fetch invoice ledger")
        raise HTTPException(status_code=503, detail="Data layer unavailable.")

    entries = [InvoiceLedgerEntry.model_validate(row) for row in raw_rows]
    return InvoiceLedgerResponse(data=entries, count=len(entries))
