"""Base vendor adapter interface."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class VendorResponse:
    """Response from a vendor API call."""
    output: str
    input_tokens: int
    output_tokens: int
    latency_ms: int
    error: str = None


class BaseVendorAdapter(ABC):
    """Abstract base class for vendor adapters."""

    @abstractmethod
    async def call(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs
    ) -> VendorResponse:
        """
        Make a call to the vendor API.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name
            **kwargs: Additional parameters (max_tokens, temperature, etc.)

        Returns:
            VendorResponse with output text and token counts

        Raises:
            Exception: If the API call fails
        """
        pass
