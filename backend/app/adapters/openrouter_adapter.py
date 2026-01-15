"""OpenRouter adapter with real API support."""

import asyncio
import random
import time
from typing import List, Dict, Any
from app.adapters.base import BaseVendorAdapter, VendorResponse
from app.utils.token_estimator import estimate_tokens
from app.config import OPENROUTER_API_KEY, USE_MOCK_ADAPTERS


class OpenRouterAdapter(BaseVendorAdapter):
    """OpenRouter adapter - unified access to many LLM providers."""

    MOCK_RESPONSES = {
        "classify_intent": "Intent: billing_inquiry",
        "draft_reply": "This is a helpful response to your inquiry.",
        "default": "This is a mock response from OpenRouter. In production, this routes to various LLM providers."
    }

    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.use_mock = USE_MOCK_ADAPTERS or not self.api_key

    async def call(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs
    ) -> VendorResponse:
        """
        Call OpenRouter API (real or mock).

        Args:
            messages: Chat messages
            model: Model name (e.g., 'openai/gpt-4-turbo', 'anthropic/claude-3-opus')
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
        """Mock OpenRouter API call."""
        # Simulate network latency
        latency = random.randint(300, 900)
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
        """Real OpenRouter API call."""
        import httpx

        start_time = time.time()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/anthropics/llm-accounting",  # Optional but recommended
            "X-Title": "AI Cost Attribution System",  # Optional but recommended
        }

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": kwargs.get('max_tokens', 1000),
            "temperature": kwargs.get('temperature', 0.7),
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"OpenRouter API error: {response.status_code} - {response.text}")

            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)

        output = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})

        # OpenRouter provides token counts
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)

        # If not provided, estimate
        if input_tokens == 0:
            input_text = " ".join([msg.get('content', '') for msg in messages])
            input_tokens = estimate_tokens(input_text)
        if output_tokens == 0:
            output_tokens = estimate_tokens(output)

        return VendorResponse(
            output=output,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms
        )
