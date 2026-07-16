"""Hallucination detection using LLM-as-judge pattern."""

import logging
from openai import AsyncOpenAI
from src.config import settings

logger = logging.getLogger(__name__)
_openai = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

JUDGE_PROMPT = """You are an expert fact-checker. Given a context and a model's answer,
determine if the answer contains information NOT supported by the context (hallucination).

Context:
{context}

Model Answer:
{answer}

Respond with JSON only:
{{"hallucination_detected": true/false, "confidence": 0.0-1.0, "reason": "brief explanation"}}"""


async def detect_hallucination(answer: str, context: str) -> dict:
    """Use GPT-4o-mini as a judge to detect hallucinations in the answer."""
    prompt = JUDGE_PROMPT.format(context=context[:3000], answer=answer)
    try:
        resp = await _openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            response_format={"type": "json_object"},
        )
        import json
        result = json.loads(resp.choices[0].message.content)
        return {
            "hallucination_detected": result.get("hallucination_detected", False),
            "hallucination_confidence": result.get("confidence", 0.0),
            "hallucination_reason": result.get("reason", ""),
        }
    except Exception as e:
        logger.error("Hallucination detection failed: %s", e)
        return {"hallucination_detected": False, "hallucination_confidence": 0.0, "hallucination_reason": str(e)}
