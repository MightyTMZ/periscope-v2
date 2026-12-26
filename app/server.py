"""Local web server. Run with: .venv/bin/python -m app.server"""
import asyncio
import os
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")

from fastapi import FastAPI, HTTPException, Request  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402
from starlette.middleware.trustedhost import TrustedHostMiddleware  # noqa: E402

from . import pipeline, store  # noqa: E402
from .llm import LLMError  # noqa: E402
from .sources import domain, normalize_url  # noqa: E402

tasks: dict[str, asyncio.Task] = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    store.mark_interrupted()
    yield
    for task in tasks.values():
        task.cancel()
    await asyncio.gather(*tasks.values(), return_exceptions=True)


app = FastAPI(title="Periscope", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])


@app.middleware("http")
async def same_origin(request: Request, call_next):
    """Investigations cost money, so don't let other websites start one through the browser."""
    origin = request.headers.get("origin")
    if request.method != "GET" and origin and urlsplit(origin).netloc != request.headers.get("host"):
        return JSONResponse({"detail": "Cross-site request refused"}, 403)
    return await call_next(request)


class NewInvestigation(BaseModel):
    target: str = Field(max_length=500)
    founder: str = Field("", max_length=500)
    objective: str = Field("", max_length=2000)
    depth: Literal["quick", "standard"] = "standard"


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    investigate: bool = False


def find(inv_id: str) -> dict:
    inv = store.get(inv_id)
    if inv is None:
        raise HTTPException(404, "No such investigation")
    return inv


@app.get("/api/investigations")
async def list_investigations():
    return [{"id": i["id"], "status": i["status"], "created": i["created"], "objective": i["objective"],
             "name": (i["plan"] or {}).get("target_name") or domain(i["target"])} for i in store.all_investigations()]


@app.post("/api/investigations", status_code=201)
async def create(body: NewInvestigation):
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise HTTPException(400, "OPENROUTER_API_KEY is not set. Add it to .env and restart.")
    try:
        target = normalize_url(body.target)
        founder = normalize_url(body.founder) if body.founder.strip() else ""
    except ValueError as e:
        raise HTTPException(400, str(e))
    inv = pipeline.new_investigation(uuid.uuid4().hex[:12], target, founder, body.objective.strip(), body.depth)
    store.save(inv)
    task = tasks[inv["id"]] = asyncio.create_task(pipeline.run(inv))
    task.add_done_callback(lambda _: tasks.pop(inv["id"], None))
    return {"id": inv["id"]}


@app.get("/api/investigations/{inv_id}")
async def read(inv_id: str):
    return find(inv_id)


@app.post("/api/investigations/{inv_id}/cancel")
async def cancel(inv_id: str):
    find(inv_id)
    if inv_id in tasks:
        tasks[inv_id].cancel()
    return {"ok": True}


@app.post("/api/investigations/{inv_id}/ask")
async def ask(inv_id: str, body: Question):
    inv = find(inv_id)
    if inv["status"] != "done":
        raise HTTPException(409, "Wait for the investigation to finish")
    try:
        return await pipeline.answer(inv, body.question.strip(), body.investigate)
    except LLMError as e:
        raise HTTPException(502, str(e))


@app.get("/icon.svg")
async def icon():
    return FileResponse(ROOT / "icon.svg", media_type="image/svg+xml")


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORT", "8000")))
