"""VDO Gen local-first MiniMax Video-01 API starter."""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
API_BASE = "https://api.replicate.com/v1"
MODEL = "minimax/video-01"
TOKEN = os.getenv("REPLICATE_API_TOKEN", "").strip()
PROMPT_OPTIMIZER = os.getenv("REPLICATE_PROMPT_OPTIMIZER", "true").lower() == "true"
jobs: dict[str, dict[str, Any]] = {}

app = FastAPI(title="VDO Gen", version="0.1.0", description="Local-first AI video generation starter")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=5, max_length=2000)


@app.get("/")
async def home():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/health")
async def health():
    return {"status": "ok", "model": MODEL, "configured": bool(TOKEN)}


@app.post("/api/generate")
async def generate(body: GenerateRequest):
    if not TOKEN:
        raise HTTPException(503, "Replicate is not configured. Add REPLICATE_API_TOKEN to your local .env file.")
    payload = {"input": {"prompt": body.prompt.strip(), "prompt_optimizer": PROMPT_OPTIMIZER}}
    try:
        async with httpx.AsyncClient(timeout=45, follow_redirects=False) as client:
            response = await client.post(
                f"{API_BASE}/models/{MODEL}/predictions",
                headers={"Authorization": f"Token {TOKEN}", "Content-Type": "application/json"},
                json=payload,
            )
            response.raise_for_status()
            prediction = response.json()
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text[:1000]
        raise HTTPException(exc.response.status_code, f"Replicate rejected the request: {detail}") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"Could not reach Replicate: {type(exc).__name__}") from exc

    prediction_id = prediction.get("id")
    if not isinstance(prediction_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", prediction_id):
        raise HTTPException(502, "Replicate returned an invalid prediction ID.")
    jobs[prediction_id] = {"id": prediction_id, "status": prediction.get("status", "starting")}
    return {"id": prediction_id, "status": jobs[prediction_id]["status"], "model": MODEL}


@app.get("/api/jobs/{prediction_id}")
async def get_job(prediction_id: str):
    if not TOKEN:
        raise HTTPException(503, "Replicate is not configured.")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", prediction_id):
        raise HTTPException(400, "Invalid prediction ID.")
    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=False) as client:
            response = await client.get(
                f"{API_BASE}/predictions/{prediction_id}",
                headers={"Authorization": f"Token {TOKEN}"},
            )
            response.raise_for_status()
            prediction = response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(exc.response.status_code, f"Replicate status request failed: {exc.response.text[:500]}") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"Could not reach Replicate: {type(exc).__name__}") from exc

    output = prediction.get("output")
    video_url = output[-1] if isinstance(output, list) and output else output if isinstance(output, str) else None
    return {
        "id": prediction_id,
        "status": prediction.get("status", "unknown"),
        "video_url": video_url,
        "error": prediction.get("error"),
        "model": MODEL,
    }
