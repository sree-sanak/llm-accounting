"""Receipt service for generating and verifying x402-style receipts."""

import json
from typing import Dict, Any
from datetime import datetime
from app.utils.signature import generate_signature, verify_signature
from app.utils.id_generator import generate_receipt_id
from app.config import HMAC_SECRET
from app.storage import create_receipt, get_receipt


class ReceiptService:
    """Service for generating and verifying usage receipts."""

    @staticmethod
    def generate_receipt(
        customer_id: str,
        job_id: str,
        task_id: str,
        request_id: str,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cost_usd: float,
        unit_price: Dict[str, Any],
        latency_ms: int,
        error: str = None,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate a usage receipt with x402-style signature.

        Args:
            customer_id: Customer identifier
            job_id: Job identifier
            task_id: Task identifier
            request_id: Request identifier
            provider: Provider name
            model: Model name
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            cost_usd: Total cost in USD
            unit_price: Pricing breakdown dict
            latency_ms: Latency in milliseconds
            error: Error message if failed
            metadata: Additional metadata

        Returns:
            Complete receipt dictionary with signature
        """
        receipt_id = generate_receipt_id()
        timestamp = datetime.utcnow().isoformat()

        # Build receipt data (before signature)
        receipt_data = {
            'receipt_id': receipt_id,
            'timestamp': timestamp,
            'customer_id': customer_id,
            'job_id': job_id,
            'task_id': task_id,
            'request_id': request_id,
            'provider': provider,
            'model': model,
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'unit_price': unit_price,
            'cost_usd': cost_usd,
            'latency_ms': latency_ms,
            'error': error,
            'metadata': metadata or {}
        }

        # Generate signature (x402-style)
        # Note: In production x402, this would be signed by the provider
        # For demo, we use HMAC with a secret key
        signature = generate_signature(receipt_data, HMAC_SECRET)
        receipt_data['signature'] = signature

        # Store receipt
        # Convert unit_price and metadata to JSON strings for storage
        storage_receipt = receipt_data.copy()
        storage_receipt['unit_price'] = json.dumps(unit_price)
        storage_receipt['metadata'] = json.dumps(metadata or {})

        create_receipt(storage_receipt)

        return receipt_data

    @staticmethod
    def verify_receipt(receipt_id: str) -> bool:
        """
        Verify a receipt's signature.

        Args:
            receipt_id: Receipt identifier

        Returns:
            True if signature is valid, False otherwise
        """
        receipt = get_receipt(receipt_id)
        if not receipt:
            return False

        # Extract signature
        signature = receipt.get('signature')
        if not signature:
            return False

        # Reconstruct receipt data without signature
        receipt_data = {k: v for k, v in receipt.items() if k != 'signature'}

        # Parse JSON strings back to dicts for verification
        if isinstance(receipt_data.get('unit_price'), str):
            receipt_data['unit_price'] = json.loads(receipt_data['unit_price'])
        if isinstance(receipt_data.get('metadata'), str):
            receipt_data['metadata'] = json.loads(receipt_data['metadata'])

        # Verify signature
        return verify_signature(receipt_data, signature, HMAC_SECRET)

    @staticmethod
    def get_receipt_payload(receipt_id: str) -> Dict[str, Any]:
        """
        Get receipt with parsed JSON fields.

        Args:
            receipt_id: Receipt identifier

        Returns:
            Receipt with parsed unit_price and metadata
        """
        receipt = get_receipt(receipt_id)
        if not receipt:
            return None

        # Parse JSON strings
        if isinstance(receipt.get('unit_price'), str):
            receipt['unit_price'] = json.loads(receipt['unit_price'])
        if isinstance(receipt.get('metadata'), str):
            receipt['metadata'] = json.loads(receipt['metadata'])

        return receipt
