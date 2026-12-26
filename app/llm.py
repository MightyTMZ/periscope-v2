"""One function for calling a model through OpenRouter and getting a typed object back."""
import asyncio
import os
from typing import TypeVar

import httpx
from pydantic import BaseModel, ConfigDict, ValidationError

URL = "https://openrouter.ai/api/v1/chat/completions"
# Judgement (planning, connecting, challenging, editing) is worth paying for; reading in bulk is not.
THINKER = os.environ.get("PERISCOPE_THINKER_MODEL", "anthropic/claude-opus-5.6")
READER = os.environ.get("PERISCOPE_READER_MODEL", "anthropic/claude-haiku-5.5")


class LLMError(Exception):
    pass


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid")


T = TypeVar("T", bound=Schema)


async def ask(client: httpx.AsyncClient, inv: dict, model: str, system: str, prompt: str,
              schema: type[T], web: bool = False, max_tokens: int = 16000) -> T:
    """Call a model, add what it cost to the investigation, and return a validated object."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise LLMError("OPENROUTER_API_KEY is not set. Add it to .env and restart.")
    body = {
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "usage": {"include": True},
        "response_format": {"type": "json_schema", "json_schema": {
            "name": schema.__name__, "strict": True, "schema": schema.model_json_schema()}},
    }
    if web:
        body["tools"] = [{"type": "openrouter:web_search", "parameters": {"max_results": 6}}]

    problem = ""
    for attempt in range(3):
        if attempt:
            await asyncio.sleep(2 * attempt)
        try:
            r = await client.post(URL, headers={"Authorization": f"Bearer {key}"}, json=body, timeout=300)
        except httpx.HTTPError as e:
            problem = f"Could not reach OpenRouter ({type(e).__name__})"
            continue
        try:
            data = r.json()
        except ValueError:
            data = {}
        if r.status_code != 200 or "choices" not in data:
            detail = (data.get("error") or {}).get("message", f"HTTP {r.status_code}")
            problem = f"OpenRouter: {detail}"
            if r.status_code in (400, 401, 402, 403, 404):
                break
            continue
        inv["cost"] += (data.get("usage") or {}).get("cost") or 0
        choice = data["choices"][0]
        try:
            return schema.model_validate_json(choice["message"].get("content") or "")
        except ValidationError:
            problem = f"{model} returned an incomplete answer ({choice.get('finish_reason')})"
    raise LLMError(problem)
