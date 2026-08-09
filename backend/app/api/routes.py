import json
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, field_validator

from ..modules.attribute_extractor import extract_attributes
from ..modules.default_inference import apply_defaults
from ..modules.lyrics_generator import (
    generate_lyrics_stream,
    generate_pronunciation_stream,
    generate_followup_stream,
)
from ..modules.safety_filter import is_safe_prompt

router = APIRouter()

SSE_HEADERS = {
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "X-Accel-Buffering": "no",
}


class GenerateRequest(BaseModel):
    prompt: str

    @field_validator("prompt")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("cannot be empty")
        return v


class PronounceRequest(BaseModel):
    lyrics: str

    @field_validator("lyrics")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("cannot be empty")
        return v


class FollowupRequest(BaseModel):
    lyrics: str
    instruction: str

    @field_validator("lyrics", "instruction")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("cannot be empty")
        return v


def _sse(generator):
    async def stream():
        try:
            async for chunk in generator:
                yield f"data: {json.dumps({'type': 'chunk', 'text': chunk})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream", headers=SSE_HEADERS)


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@router.post("/generate")
async def generate_lyrics(req: GenerateRequest) -> StreamingResponse:
    is_safe, reason = is_safe_prompt(req.prompt)
    if not is_safe:
        async def _err():
            yield f"data: {json.dumps({'type': 'error', 'message': reason})}\n\n"
        return StreamingResponse(_err(), media_type="text/event-stream")

    attrs = extract_attributes(req.prompt)
    attrs = apply_defaults(attrs)
    return _sse(generate_lyrics_stream(attrs))


@router.post("/pronounce")
async def pronounce_lyrics(req: PronounceRequest) -> StreamingResponse:
    return _sse(generate_pronunciation_stream(req.lyrics))


@router.post("/followup")
async def followup_lyrics(req: FollowupRequest) -> StreamingResponse:
    return _sse(generate_followup_stream(req.lyrics, req.instruction))
