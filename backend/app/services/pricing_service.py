"""Pricing service for calculating LLM costs."""

from typing import Dict, Any
from app.config import PRICING_TABLE


class PricingService:
    """Service for calculating costs based on token usage."""

    @staticmethod
    def get_pricing(provider: str, model: str) -> Dict[str, float]:
        """
        Get pricing for a specific provider and model.

        Args:
            provider: Provider name (e.g., 'openai', 'anthropic')
            model: Model name (e.g., 'gpt-4-turbo')

        Returns:
            Pricing dict with input_per_1k and output_per_1k

        Raises:
            ValueError: If provider/model combination not found
        """
        key = f"{provider}:{model}"
        pricing = PRICING_TABLE.get(key)

        if not pricing:
            # Try without provider prefix (fallback)
            pricing = PRICING_TABLE.get(model)

        if not pricing:
            raise ValueError(f"No pricing found for {provider}:{model}")

        return pricing

    @staticmethod
    def calculate_cost(
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> Dict[str, Any]:
        """
        Calculate cost for a model call.

        Args:
            provider: Provider name
            model: Model name
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens

        Returns:
            Dict containing:
                - cost_usd: Total cost in USD
                - unit_price: Pricing breakdown
                - breakdown: Cost per token type
        """
        pricing = PricingService.get_pricing(provider, model)

        input_cost = (input_tokens / 1000) * pricing['input_per_1k']
        output_cost = (output_tokens / 1000) * pricing['output_per_1k']
        total_cost = input_cost + output_cost

        return {
            'cost_usd': round(total_cost, 6),
            'unit_price': {
                'input_per_1k': pricing['input_per_1k'],
                'output_per_1k': pricing['output_per_1k'],
                'currency': 'USD'
            },
            'breakdown': {
                'input_cost_usd': round(input_cost, 6),
                'output_cost_usd': round(output_cost, 6),
                'input_tokens': input_tokens,
                'output_tokens': output_tokens
            }
        }
