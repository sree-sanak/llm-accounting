"""Receipts API routes."""

import json
from typing import Optional
from fastapi import APIRouter, Query
from app.storage import get_receipts, get_receipt
from app.services.receipt_service import ReceiptService

router = APIRouter()
receipt_service = ReceiptService()


@router.get("/receipts")
async def list_receipts(
    customer_id: Optional[str] = Query(None, description="Filter by customer ID"),
    job_id: Optional[str] = Query(None, description="Filter by job ID"),
    provider: Optional[str] = Query(None, description="Filter by provider"),
    model: Optional[str] = Query(None, description="Filter by model"),
    from_date: Optional[str] = Query(None, alias="from", description="Filter from date (ISO format)"),
    to_date: Optional[str] = Query(None, alias="to", description="Filter to date (ISO format)"),
):
    """
    List usage receipts with optional filtering.

    Returns an array of receipts sorted by timestamp (most recent first).
    """
    receipts = get_receipts(
        customer_id=customer_id,
        job_id=job_id,
        provider=provider,
        model=model,
        from_date=from_date,
        to_date=to_date
    )

    # Parse JSON fields for response
    for receipt in receipts:
        if isinstance(receipt.get('unit_price'), str):
            receipt['unit_price'] = json.loads(receipt['unit_price'])
        if isinstance(receipt.get('metadata'), str):
            receipt['metadata'] = json.loads(receipt['metadata'])

    return receipts


@router.get("/receipts/{receipt_id}")
async def get_receipt_detail(receipt_id: str):
    """
    Get a specific receipt by ID.

    Includes full details and signature for verification.
    """
    receipt = receipt_service.get_receipt_payload(receipt_id)
    if not receipt:
        return {"error": "Receipt not found"}, 404

    return receipt


@router.post("/receipts/{receipt_id}/verify")
async def verify_receipt(receipt_id: str):
    """
    Verify a receipt's signature.

    Returns verification status (x402-style verification).
    """
    is_valid = receipt_service.verify_receipt(receipt_id)

    return {
        "receipt_id": receipt_id,
        "valid": is_valid,
        "verification_method": "HMAC-SHA256",
        "message": "Signature valid" if is_valid else "Signature invalid"
    }
