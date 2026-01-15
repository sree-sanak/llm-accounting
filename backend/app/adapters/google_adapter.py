"""Google adapter with real API support."""

import asyncio
import random
import time
from typing import List, Dict, Any
from app.adapters.base import BaseVendorAdapter, VendorResponse
from app.utils.token_estimator import estimate_tokens
from app.config import GOOGLE_API_KEY, USE_MOCK_ADAPTERS


class GoogleAdapter(BaseVendorAdapter):
    """Google adapter with real API support."""

    MOCK_RESPONSES = {
        "safety_check": "SAFE",
        "default": "This is a mock response from Google Gemini. In production, this would call the actual Google AI API."
    }

    def __init__(self):
        self.api_key = GOOGLE_API_KEY
        self.use_mock = USE_MOCK_ADAPTERS or not self.api_key

    async def call(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs
    ) -> VendorResponse:
        """
        Call Google API (real or mock).

        Args:
            messages: Chat messages
            model: Model name (e.g., 'gemini-pro')
            **kwargs: Additional parameters

        Returns:
            VendorResponse with mocked data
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
        """Mock Google API call."""
        # Simulate network latency (usually fast)
        latency = random.randint(150, 500)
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
        """Real Google API call."""
        import httpx

        start_time = time.time()

        # Convert messages to Gemini format
        prompt_parts = []
        for msg in messages:
            role = "user" if msg["role"] in ["user", "system"] else "model"
            prompt_parts.append({
                "role": role,
                "parts": [{"text": msg["content"]}]
            })

        payload = {
            "contents": prompt_parts,
            "generationConfig": {
                "temperature": kwargs.get('temperature', 0.7),
                "maxOutputTokens": kwargs.get('max_tokens', 1000)
            }
        }

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.api_key}"

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload)

            if response.status_code != 200:
                raise Exception(f"Google API error: {response.status_code} - {response.text}")

            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)

        output = data["candidates"][0]["content"]["parts"][0]["text"]

        # Google doesn't always return token counts, estimate if needed
        usage_metadata = data.get("usageMetadata", {})
        input_tokens = usage_metadata.get("promptTokenCount", estimate_tokens(" ".join([m["content"] for m in messages])))
        output_tokens = usage_metadata.get("candidatesTokenCount", estimate_tokens(output))

        return VendorResponse(
            output=output,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms
        )
