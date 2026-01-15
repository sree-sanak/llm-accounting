"""Token estimation utilities."""


def estimate_tokens(text: str) -> int:
    """
    Estimate token count from text.

    Simple approximation: ~4 characters per token for English text.
    For production, consider using tiktoken for more accurate estimates.

    Args:
        text: Input text

    Returns:
        Estimated token count
    """
    if not text:
        return 0
    return max(1, len(text) // 4)


def estimate_tokens_tiktoken(text: str, model: str = "gpt-4") -> int:
    """
    Estimate tokens using tiktoken library (more accurate).

    Args:
        text: Input text
        model: Model name for encoding

    Returns:
        Accurate token count
    """
    try:
        import tiktoken
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except ImportError:
        # Fall back to simple estimation if tiktoken not available
        return estimate_tokens(text)
    except Exception:
        # Fall back to simple estimation on any error
        return estimate_tokens(text)
