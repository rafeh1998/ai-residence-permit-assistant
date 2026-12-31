"""Pure answer validation shared by the flow, summary, review, and PDF."""

from __future__ import annotations

from typing import Any

from backend.spec import Contract, Question


def normalize_answer(question: Question, value: Any) -> Any:
    if question.type in {"text", "date"} and isinstance(value, str):
        return value.strip()
    return value


def validate_answer(question: Question, value: Any) -> list[str]:
    if question.type in {"text", "date"}:
        if not isinstance(value, str):
            return ["Answer must be text."]
        if question.required and not value.strip():
            return ["Answer is required."]
        return []

    if question.type == "boolean":
        if not isinstance(value, bool):
            return ["Answer must be yes or no."]
        return []

    return []


def validate_answers(contract: Contract, answers: dict[str, Any]) -> dict[str, list[str]]:
    """Return errors for every required runtime question."""
    errors: dict[str, list[str]] = {}
    for question in contract.questions:
        if question.id not in answers:
            if question.required:
                errors[question.id] = ["Answer is required."]
            continue
        question_errors = validate_answer(question, answers[question.id])
        if question_errors:
            errors[question.id] = question_errors
    return errors
