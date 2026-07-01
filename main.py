import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from openai import APIConnectionError, APIError, OpenAI
from pydantic import BaseModel, Field

load_dotenv()

PROJECT_ROOT = Path(__file__).parent
PROMPT_PATH = PROJECT_ROOT / "prompts" / "case_prompt.txt"

app = FastAPI(title="Sports Injury Triage and Recovery Support")


class AnalyzeRequest(BaseModel):
    case_text: str = Field(min_length=1)


def json_response(content: dict, status_code: int = 200) -> JSONResponse:
    return JSONResponse(status_code=status_code, content=content)


def get_client() -> OpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="DEEPSEEK_API_KEY is not configured")
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def load_prompt() -> str:
    if not PROMPT_PATH.exists():
        raise HTTPException(status_code=500, detail="Prompt file not found")
    return PROMPT_PATH.read_text(encoding="utf-8")


def extract_json(text: str) -> dict:
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=502, detail="Model did not return valid JSON") from exc


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    return json_response({"error": detail}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return json_response({"error": exc.errors()}, status_code=422)


@app.get("/")
def root() -> JSONResponse:
    return json_response(
        {
            "name": "Sports Injury Triage and Recovery Support",
            "endpoints": {
                "analyze": "POST /analyze",
                "ui": "GET /ui/",
            },
        }
    )


@app.post("/analyze")
def analyze(request: AnalyzeRequest) -> JSONResponse:
    client = get_client()
    system_prompt = load_prompt()
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.case_text},
            ],
            response_format={"type": "json_object"},
        )
    except APIConnectionError as exc:
        raise HTTPException(status_code=502, detail="Could not connect to DeepSeek API") from exc
    except APIError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    content = response.choices[0].message.content or ""
    return json_response(extract_json(content))


app.mount("/ui", StaticFiles(directory=PROJECT_ROOT, html=True), name="ui")
