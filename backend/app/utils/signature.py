"""HMAC signature utilities for x402-style receipt verification."""

import hmac
import hashlib
import json
from typing import Dict, Any


def generate_signature(data: Dict[str, Any], secret: str) -> str:
    """
    Generate HMAC-SHA256 signature for receipt data.

    Args:
        data: Receipt data dictionary
        secret: HMAC secret key

    Returns:
        Hex-encoded signature string
    """
    # Create canonical JSON representation (sorted keys for deterministic output)
    canonical_json = json.dumps(data, sort_keys=True, separators=(',', ':'))

    # Generate HMAC-SHA256 signature
    signature = hmac.new(
        secret.encode('utf-8'),
        canonical_json.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()

    return signature


def verify_signature(data: Dict[str, Any], signature: str, secret: str) -> bool:
    """
    Verify HMAC signature for receipt data.

    Args:
        data: Receipt data dictionary
        signature: Signature to verify
        secret: HMAC secret key

    Returns:
        True if signature is valid, False otherwise
    """
    expected_signature = generate_signature(data, secret)
    return hmac.compare_digest(expected_signature, signature)
