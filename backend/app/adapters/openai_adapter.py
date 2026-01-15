"""OpenAI adapter with real API support."""

import asyncio
import random
import time
from typing import List, Dict, Any
from app.adapters.base import BaseVendorAdapter, VendorResponse
from app.utils.token_estimator import estimate_tokens
from app.config import OPENAI_API_KEY, USE_MOCK_ADAPTERS


class OpenAIAdapter(BaseVendorAdapter):
    """OpenAI adapter with real API support."""

    # Mock responses for when API key is not available
    MOCK_RESPONSES = {
        "classify_intent": "Intent: billing_inquiry",
        "extract_fields": '{"invoice_number": "INV-2024-001", "amount": "$1,234.56", "due_date": "2024-02-15", "vendor_name": "Acme Corp"}',
        "default": "This is a mock response from OpenAI GPT model. In production, this would call the actual OpenAI API."
    }

    def __init__(self):
        self.api_key = OPENAI_API_KEY
        self.use_mock = USE_MOCK_ADAPTERS or not self.api_key

    async def call(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs
    ) -> VendorResponse:
        """
        Call OpenAI API (real or mock).

        Args:
            messages: Chat messages
            model: Model name (e.g., 'gpt-4-turbo')
            **kwargs: Additional parameters

        Returns:
            VendorResponse with API data
        """
        # Check if we should simulate a failure
        if kwargs.get('simulate_failure'):
            raise Exception("Simulated API failure from OpenAI")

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
        """Mock OpenAI API call."""
        # Simulate network latency
        latency = random.randint(200, 800)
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
        """Real OpenAI API call."""
        import httpx

        start_time = time.time()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": kwargs.get('max_tokens', 1000),
            "temperature": kwargs.get('temperature', 0.7)
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"OpenAI API error: {response.status_code} - {response.text}")

            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)

        output = data["choices"][0]["message"]["content"]
        usage = data["usage"]

        return VendorResponse(
            output=output,
            input_tokens=usage["prompt_tokens"],
            output_tokens=usage["completion_tokens"],
            latency_ms=latency_ms
        )
