"""Configuration and settings for the AI Cost Attribution System."""

import os
from typing import Dict

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/llm_accounting.db")

# HMAC secret for receipt signatures (x402-style)
HMAC_SECRET = os.getenv("HMAC_SECRET", "demo-secret-key-change-in-production")

# API Keys for real vendor calls
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

# Use mock adapters if API keys are not provided
USE_MOCK_ADAPTERS = not (OPENAI_API_KEY or ANTHROPIC_API_KEY or GOOGLE_API_KEY or OPENROUTER_API_KEY)

# Pricing table for different providers and models
# Format: "provider:model" -> {"input_per_1k": float, "output_per_1k": float}
PRICING_TABLE: Dict[str, Dict[str, float]] = {
    # OpenAI models
    "openai:gpt-4-turbo": {
        "input_per_1k": 0.01,
        "output_per_1k": 0.03,
    },
    "openai:gpt-4-turbo-mini": {
        "input_per_1k": 0.00015,
        "output_per_1k": 0.0006,
    },
    "openai:gpt-4o": {
        "input_per_1k": 0.005,
        "output_per_1k": 0.015,
    },

    # Anthropic models
    "anthropic:claude-3-opus-20240229": {
        "input_per_1k": 0.015,
        "output_per_1k": 0.075,
    },
    "anthropic:claude-3-sonnet-20240229": {
        "input_per_1k": 0.003,
        "output_per_1k": 0.015,
    },
    "anthropic:claude-3-haiku-20240307": {
        "input_per_1k": 0.00025,
        "output_per_1k": 0.00125,
    },

    # Google models
    "google:gemini-pro": {
        "input_per_1k": 0.00025,
        "output_per_1k": 0.0005,
    },
    "google:gemini-pro-vision": {
        "input_per_1k": 0.00025,
        "output_per_1k": 0.0005,
    },

    # OpenRouter aggregator - provides access to many models
    # Pricing varies by model, these are examples
    "openrouter:auto": {
        "input_per_1k": 0.001,
        "output_per_1k": 0.002,
    },
    "openrouter:openai/gpt-4-turbo": {
        "input_per_1k": 0.01,
        "output_per_1k": 0.03,
    },
    "openrouter:anthropic/claude-3-opus": {
        "input_per_1k": 0.015,
        "output_per_1k": 0.075,
    },
    "openrouter:anthropic/claude-3-sonnet": {
        "input_per_1k": 0.003,
        "output_per_1k": 0.015,
    },
    "openrouter:meta-llama/llama-3.1-70b-instruct": {
        "input_per_1k": 0.00052,
        "output_per_1k": 0.00075,
    },
    "openrouter:google/gemini-pro": {
        "input_per_1k": 0.000125,
        "output_per_1k": 0.000375,
    },
}

# CORS settings
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
]
