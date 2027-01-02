"""Stateless runtime flow shared by every API client."""

from __future__ import annotations

from typing import Any

from backend.review import legacy_review_warnings
from backend.spec import Contract, Question
from backend.validation import is_visible, normalize_answer, validate_answer


class QuestionNotFoundError(Exception):
    def __init__(self, question_id: str) -> None:
        super().__init__(question_id)
        self.question_id = question_id


class FlowValidationError(Exception):
    def __init__(self, field_errors: dict[str, list[str]]) -> None:
        super().__init__("Answer validation failed.")
        self.field_errors = field_errors


def clean_answers(contract: Contract, answers: dict[str, Any]) -> dict[str, Any]:
    return {
        question.id: answers[question.id]
        for question in contract.questions
        if question.id in answers and is_visible(question, answers)
    }


def _question_payload(question: Question) -> dict[str, Any]:
    return {
        "id": question.id,
        "text": question.text,
        "type": question.type,
        "required": question.required,
    }


def _question_screen(
    contract: Contract,
    answers: dict[str, Any],
    question: Question,
    mode: str,
    answer: Any = None,
) -> dict[str, Any]:
    index = next(
        index
        for index, candidate in enumerate(contract.questions)
        if candidate.id == question.id
    )
    return {
        "kind": "question",
        "question": _question_payload(question),
        "mode": mode,
        "progress": {
            "answered": len(answers),
            "number": index + 1,
            "total": len(contract.questions),
        },
        "answer": answer,
        "warnings": legacy_review_warnings(answers),
    }


def _summary_screen(contract: Contract, answers: dict[str, Any]) -> dict[str, Any]:
    items = []
    for question in contract.questions:
        if question.id not in answers:
            continue
        value = answers[question.id]
        if isinstance(value, bool):
            value = "Yes" if value else "No"
        items.append(
            {
                "id": question.id,
                "label": question.text,
                "value": value,
            }
        )
    return {
        "kind": "summary",
        "items": items,
        "warnings": legacy_review_warnings(answers),
    }


def _next_question(contract: Contract, answers: dict[str, Any]) -> Question | None:
    return next(
        (question for question in contract.questions if question.id not in answers),
        None,
    )


def _screen_for_answers(
    contract: Contract,
    answers: dict[str, Any],
) -> dict[str, Any]:
    question = _next_question(contract, answers)
    if question is None:
        return _summary_screen(contract, answers)
    return _question_screen(contract, answers, question, mode="normal")


def _require_question(contract: Contract, question_id: str) -> Question:
    try:
        return contract.question(question_id)
    except KeyError as error:
        raise QuestionNotFoundError(question_id) from error


def open_flow(contract: Contract, answers: dict[str, Any]) -> dict[str, Any]:
    cleaned = clean_answers(contract, answers)
    return {"screen": _screen_for_answers(contract, cleaned), "answers": cleaned}


def accept_answer(
    contract: Contract,
    answers: dict[str, Any],
    question_id: str,
    value: Any,
    mode: str = "normal",
) -> dict[str, Any]:
    question = _require_question(contract, question_id)
    errors = validate_answer(question, value)
    if errors:
        raise FlowValidationError({question_id: errors})

    cleaned = clean_answers(contract, answers)
    cleaned[question_id] = normalize_answer(question, value)
    return {"screen": _screen_for_answers(contract, cleaned), "answers": cleaned}


def go_back(
    contract: Contract,
    answers: dict[str, Any],
    current_question_id: str,
) -> dict[str, Any]:
    current = _require_question(contract, current_question_id)
    cleaned = clean_answers(contract, answers)
    index = next(
        index
        for index, question in enumerate(contract.questions)
        if question.id == current.id
    )
    previous = contract.questions[max(0, index - 1)]
    return {
        "screen": _question_screen(
            contract,
            cleaned,
            previous,
            mode="normal",
            answer=cleaned.get(previous.id),
        ),
        "answers": cleaned,
    }


def show_question_for_edit(
    contract: Contract,
    answers: dict[str, Any],
    question_id: str,
) -> dict[str, Any]:
    question = _require_question(contract, question_id)
    cleaned = clean_answers(contract, answers)
    return {
        "screen": _question_screen(
            contract,
            cleaned,
            question,
            mode="edit",
            answer=cleaned.get(question.id),
        ),
        "answers": cleaned,
    }
