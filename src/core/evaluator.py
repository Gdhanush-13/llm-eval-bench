"""Core evaluation engine — runs prompts against LLMs and scores outputs."""

import asyncio
import logging
import time
from typing import Any

from openai import AsyncOpenAI
from src.config import settings

logger = logging.getLogger(__name__)
_openai = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def run_inference(prompt: str, model: str = None, temperature: float = 0.0) -> dict[str, Any]:
    """Run a single prompt against the LLM and return output + latency."""
    model = model or settings.OPENAI_MODEL
    t0 = time.monotonic()
    resp = await _openai.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
    )
    latency_ms = (time.monotonic() - t0) * 1000
    return {
        "output": resp.choices[0].message.content,
        "model": model,
        "latency_ms": round(latency_ms, 2),
        "prompt_tokens": resp.usage.prompt_tokens,
        "completion_tokens": resp.usage.completion_tokens,
    }


async def evaluate_batch(dataset: list[dict], prompt_template: str, model: str = None) -> list[dict]:
    """Evaluate a list of {input, expected_output} examples concurrently."""
    async def _eval_one(item: dict) -> dict:
        prompt = prompt_template.format(**item)
        result = await run_inference(prompt, model=model)
        from src.core.metrics import compute_metrics
        scores = compute_metrics(result["output"], item.get("expected_output", ""))
        return {**item, **result, **scores}

    return await asyncio.gather(*[_eval_one(item) for item in dataset])
