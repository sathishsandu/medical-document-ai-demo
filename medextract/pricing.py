"""List prices in USD per million tokens.

Checked on 2026-12-24 at https://platform.claude.com/docs/en/about-claude/pricing
Update these if the prices change. Thinking tokens are billed as output tokens.
"""

PRICES_CHECKED = "2026-12-24"
PRICES = {
    "claude-opus-5-6": (4.00, 20.00),
    "claude-sonnet-5-6": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),  # prompts up to 100K tokens
}


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Cost of a run, or None when the model's price is not listed above."""
    if model not in PRICES:
        return None
    price_in, price_out = PRICES[model]
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 6)
