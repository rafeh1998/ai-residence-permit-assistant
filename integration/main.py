"""Integrated FastAPI app: serves the frontend, step engine and PDF generation."""

from __future__ import annotations

import itertools
import json
import sys
import threading
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

INTEGRATION_DIR = Path(__file__).resolve().parent
REPO_ROOT = INTEGRATION_DIR.parent
BACKEND_DIR = REPO_ROOT / "backend"

for path in (REPO_ROOT, BACKEND_DIR, REPO_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from integration.api import error_response, router as api_router  # noqa: E402
from step_engine import next_step  # noqa: E402
from pdf_service.fill_pdf import fill_pdf, make_template  # noqa: E402

TEMPLATE_PATH = INTEGRATION_DIR / "templates" / "placeholder.pdf"
GENERATED_DIR = INTEGRATION_DIR / "generated"
FIELD_MAP_PATH = REPO_ROOT / "spec" / "field_maps" / "darmstadt.json"
FRONTEND_DIR = REPO_ROOT / "frontend"

app = FastAPI(title="AI Residence Permit Assistant (Integrated)")
app.include_router(api_router)


@app.exception_handler(RequestValidationError)
async def request_validation_error(_request: Request, error: RequestValidationError):
    field_errors: dict[str, list[str]] = {}
    for item in error.errors():
        location = [part for part in item["loc"] if part != "body"]
        field = ".".join(str(part) for part in location) or "request"
        field_errors.setdefault(field, []).append(item["msg"])
    return error_response("Request validation failed.", 422, field_errors)


_counter = itertools.count(1)
_counter_lock = threading.Lock()


class NextStepRequest(BaseModel):
    session_id: str = "anonymous"
    # The backend contract uses current_answers; the frontend sends answers.
    current_answers: dict[str, Any] = Field(default_factory=dict)
    answers: dict[str, Any] = Field(default_factory=dict)


class GeneratePdfRequest(BaseModel):
    session_id: str
    answers: dict[str, Any] = Field(default_factory=dict)


def load_field_map() -> dict[str, str]:
    raw = json.loads(FIELD_MAP_PATH.read_text(encoding="utf-8"))
    return {key: value for key, value in raw.items() if value}


def safe_session_id(session_id: str) -> str:
    cleaned = "".join(c for c in session_id if c.isalnum() or c in "-_")
    return cleaned or "session"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/next-step")
def post_next_step(request: NextStepRequest):
    answers = request.current_answers or request.answers
    return next_step(answers)


@app.post("/generate-pdf")
def generate_pdf(request: GeneratePdfRequest):
    if not TEMPLATE_PATH.exists():
        make_template(str(TEMPLATE_PATH))

    with _counter_lock:
        index = next(_counter)

    filename = f"{safe_session_id(request.session_id)}_{index}.pdf"
    out_path = GENERATED_DIR / filename
    fill_pdf(request.answers, load_field_map(), str(TEMPLATE_PATH), str(out_path))
    return {"download_url": f"/downloads/{filename}"}


@app.get("/downloads/{filename}")
def download(filename: str):
    # Reject any path component: only files directly inside generated/ are served.
    if Path(filename).name != filename:
        raise HTTPException(status_code=404, detail="Not found")
    path = (GENERATED_DIR / filename).resolve()
    if path.parent != GENERATED_DIR.resolve() or not path.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(path, media_type="application/pdf", filename=filename)


# Mount last so API routes take precedence.
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
