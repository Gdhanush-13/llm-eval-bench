"""Benchmark dataset management."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import uuid
import datetime

router = APIRouter()
_benchmarks: dict[str, dict] = {}


class BenchmarkCreate(BaseModel):
    name: str
    description: str = ""
    dataset: list[dict]  # [{input, expected_output, ...}]
    tags: list[str] = []


@router.post("/", status_code=201)
async def create_benchmark(req: BenchmarkCreate):
    bid = str(uuid.uuid4())
    _benchmarks[bid] = {
        "id": bid, "name": req.name, "description": req.description,
        "dataset": req.dataset, "tags": req.tags, "size": len(req.dataset),
        "created_at": datetime.datetime.utcnow().isoformat(),
    }
    return _benchmarks[bid]


@router.get("/")
async def list_benchmarks():
    return [{"id": v["id"], "name": v["name"], "size": v["size"], "tags": v["tags"]}
            for v in _benchmarks.values()]


@router.get("/{benchmark_id}")
async def get_benchmark(benchmark_id: str):
    if benchmark_id not in _benchmarks:
        raise HTTPException(404, "Benchmark not found")
    return _benchmarks[benchmark_id]
