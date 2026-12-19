"""FastAPI app exposing the deterministic step engine."""

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel, Field

from step_engine import next_step

app = FastAPI(title="AI Residence Permit Assistant")


class NextStepRequest(BaseModel):
    session_id: str
    current_answers: dict[str, Any] = Field(default_factory=dict)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/next-step")
def post_next_step(request: NextStepRequest):
    return next_step(request.current_answers)
