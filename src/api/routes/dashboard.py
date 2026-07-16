"""Dashboard aggregation endpoint."""
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def dashboard():
    return {
        "total_eval_runs": 0,
        "total_prompts": 0,
        "total_benchmarks": 0,
        "avg_token_f1_7d": 0.0,
        "hallucination_rate_7d": 0.0,
        "top_models": [],
    }
