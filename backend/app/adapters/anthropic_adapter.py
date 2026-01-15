"""Anthropic adapter with real API support."""

import asyncio
import random
import time
from typing import List, Dict, Any
from app.adapters.base import BaseVendorAdapter, VendorResponse
from app.utils.token_estimator import estimate_tokens
from app.config import ANTHROPIC_API_KEY, USE_MOCK_ADAPTERS


class AnthropicAdapter(BaseVendorAdapter):
    """Anthropic adapter with real API support."""

    MOCK_RESPONSES = {
        "draft_reply": """Dear Customer,

Thank you for reaching out regarding the duplicate charge on your account.

I've reviewed your account (Account #12345) and can confirm that there was indeed a duplicate charge on your last invoice. I sincerely apologize for this error.

I'm processing a full refund for the duplicate amount, which should appear in your account within 3-5 business days. You'll receive a confirmation email once the refund has been processed.

If you have any other questions or concerns, please don't hesitate to contact us.

Best regards,
Customer Support Team""",
        "extract_fields_retry": '{"invoice_number": "INV-2024-001", "amount": "$1,234.56", "due_date": "2024-02-15", "vendor_name": "Acme Corp"}',
        "default": "This is a mock response from Anthropic Claude. In production, this would call the actual Anthropic API."
    }

    def __init__(self):
        self.api_key = ANTHROPIC_API_KEY
        self.use_mock = USE_MOCK_ADAPTERS or not self.api_key

    async def call(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs
    ) -> VendorResponse:
        """
        Call Anthropic API (real or mock).

        Args:
            messages: Chat messages
            model: Model name (e.g., 'claude-3-opus-20240229')
            **kwargs: Additional parameters

        Returns:
            VendorResponse with API data
        """
        if self.use_mock:
            return await self._mock_call(messages, model, **kwargs)
        else:
            return await self._real_call(messages, model, **kwargs)

    async def _mock_call(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs
    ) -> VendorResponse:
        """Mock Anthropic API call."""
        # Simulate network latency (slightly longer for Anthropic)
        latency = random.randint(300, 1000)
        await asyncio.sleep(latency / 1000)

        # Get task name to determine response
        task_name = kwargs.get('task_name', 'default')
        output = self.MOCK_RESPONSES.get(task_name, self.MOCK_RESPONSES['default'])

        # Estimate tokens
        input_text = " ".join([msg.get('content', '') for msg in messages])
        input_tokens = estimate_tokens(input_text)
        output_tokens = estimate_tokens(output)

        return VendorResponse(
            output=output,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency
        )

    async def _real_call(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs
    ) -> VendorResponse:
        """Real Anthropic API call."""
        import httpx

        start_time = time.time()

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }

        # Convert messages to Anthropic format
        # Extract system message if present
        system_message = None
        formatted_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                formatted_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        payload = {
            "model": model,
            "messages": formatted_messages,
            "max_tokens": kwargs.get('max_tokens', 1000),
            "temperature": kwargs.get('temperature', 0.7)
        }

        if system_message:
            payload["system"] = system_message

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"Anthropic API error: {response.status_code} - {response.text}")

            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)

        output = data["content"][0]["text"]
        usage = data["usage"]

        return VendorResponse(
            output=output,
            input_tokens=usage["input_tokens"],
            output_tokens=usage["output_tokens"],
            latency_ms=latency_ms
        )
