"""Evaluation run endpoints."""
import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from src.core.evaluator import evaluate_batch
from src.core.hallucination import detect_hallucination

router = APIRouter()


class EvalRunRequest(BaseModel):
    dataset: list[dict]
    prompt_template: str
    model: Optional[str] = None
    check_hallucination: bool = False
    context: Optional[str] = None


class EvalRunResponse(BaseModel):
    run_id: str
    results: list[dict]
    summary: dict


@router.post("/run", response_model=EvalRunResponse)
async def run_eval(req: EvalRunRequest):
    try:
        run_id = str(uuid.uuid4())
        results = await evaluate_batch(req.dataset, req.prompt_template, req.model)
        if req.check_hallucination and req.context:
            for r in results:
                h = await detect_hallucination(r.get("output", ""), req.context)
                r.update(h)
        avg_f1 = sum(r.get("token_f1", 0) for r in results) / max(len(results), 1)
        avg_latency = sum(r.get("latency_ms", 0) for r in results) / max(len(results), 1)
        hallucinations = sum(1 for r in results if r.get("hallucination_detected", False))
        return EvalRunResponse(
            run_id=run_id,
            results=results,
            summary={
                "total": len(results),
                "avg_token_f1": round(avg_f1, 4),
                "avg_latency_ms": round(avg_latency, 2),
                "hallucinations_detected": hallucinations,
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
