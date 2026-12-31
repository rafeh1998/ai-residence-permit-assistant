"""Single FastAPI app serving the typed API and the built React frontend."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles

INTEGRATION_DIR = Path(__file__).resolve().parent
REPO_ROOT = INTEGRATION_DIR.parent
BACKEND_DIR = REPO_ROOT / "backend"
FRONTEND_DIST = REPO_ROOT / "frontend" / "dist"

for path in (REPO_ROOT, BACKEND_DIR, INTEGRATION_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from integration.api import error_response, router as api_router  # noqa: E402

app = FastAPI(title="AI Residence Permit Assistant")
app.include_router(api_router)


@app.exception_handler(RequestValidationError)
async def request_validation_error(_request: Request, error: RequestValidationError):
    field_errors: dict[str, list[str]] = {}
    for item in error.errors():
        location = [part for part in item["loc"] if part != "body"]
        field = ".".join(str(part) for part in location) or "request"
        field_errors.setdefault(field, []).append(item["msg"])
    return error_response("Request validation failed.", 422, field_errors)


@app.get("/health")
def health():
    return {"status": "ok"}


if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
