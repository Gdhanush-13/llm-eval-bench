"""Prompt version registry endpoints."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid, datetime

router = APIRouter()
_store: dict[str, list[dict]] = {}  # prompt_name -> [versions]


class PromptVersion(BaseModel):
    name: str
    template: str
    description: str = ""
    tags: list[str] = []


class PromptVersionResponse(BaseModel):
    id: str
    name: str
    version: int
    template: str
    description: str
    tags: list[str]
    created_at: str


@router.post("/", response_model=PromptVersionResponse, status_code=201)
async def create_version(req: PromptVersion):
    versions = _store.setdefault(req.name, [])
    entry = {
        "id": str(uuid.uuid4()),
        "name": req.name,
        "version": len(versions) + 1,
        "template": req.template,
        "description": req.description,
        "tags": req.tags,
        "created_at": datetime.datetime.utcnow().isoformat(),
    }
    versions.append(entry)
    return entry


@router.get("/{name}", response_model=list[PromptVersionResponse])
async def list_versions(name: str):
    if name not in _store:
        raise HTTPException(404, "Prompt not found")
    return _store[name]


@router.get("/{name}/latest", response_model=PromptVersionResponse)
async def get_latest(name: str):
    if name not in _store or not _store[name]:
        raise HTTPException(404, "Prompt not found")
    return _store[name][-1]
