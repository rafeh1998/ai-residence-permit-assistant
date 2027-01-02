"""Stateless runtime flow shared by every API client."""

from __future__ import annotations

from datetime import date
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
        "choices": list(question.choices),
        "min_items": question.min_items,
        "max_items": question.max_items,
        "default": question.default,
        "item_fields": {
            field_id: _question_payload(field_question)
            for field_id, field_question in question.item_fields.items()
        },
        "section": question.section,
    }


def _visible_questions(contract: Contract, answers: dict[str, Any]) -> list[Question]:
    return [
        question
        for question in contract.questions
        if is_visible(question, answers)
    ]


def _question_screen(
    contract: Contract,
    answers: dict[str, Any],
    question: Question,
    mode: str,
    answer: Any = None,
) -> dict[str, Any]:
    visible = _visible_questions(contract, answers)
    index = next(
        index
        for index, candidate in enumerate(visible)
        if candidate.id == question.id
    )
    return {
        "kind": "question",
        "question": _question_payload(question),
        "mode": mode,
        "progress": {
            "answered": len(answers),
            "number": index + 1,
            "section": question.section,
        },
        "answer": answer,
        "warnings": legacy_review_warnings(answers),
    }


def _format_date(value: str) -> str:
    try:
        return date.fromisoformat(value).strftime("%d.%m.%Y")
    except ValueError:
        return value


def _choice_label(question: Question, value: str) -> str:
    for choice in question.choices:
        if choice["value"] == value:
            return choice["label"]
    return value


def _format_answer(question: Question, value: Any) -> str:
    if question.type == "boolean":
        return "Yes" if value else "No"
    if question.type == "date":
        return _format_date(value)
    if question.type == "choice":
        return _choice_label(question, value)
    if question.type == "multichoice":
        if not value:
            return "None"
        return ", ".join(_choice_label(question, item) for item in value)
    if question.type == "text_list":
        if not value:
            return "None"
        return ", ".join(value)
    if question.type == "record_list":
        if not value:
            return "None"
        entries = []
        for entry in value:
            details = []
            for field_id, field_question in question.item_fields.items():
                field_value = entry.get(field_id)
                if field_value in (None, ""):
                    continue
                details.append(
                    f"{field_question.text}: {_format_answer(field_question, field_value)}"
                )
            entries.append("; ".join(details))
        return " | ".join(entries)
    return str(value)


def _summary_screen(contract: Contract, answers: dict[str, Any]) -> dict[str, Any]:
    sections: list[dict[str, Any]] = []
    by_title: dict[str, dict[str, Any]] = {}
    for question in contract.questions:
        if question.id not in answers or not is_visible(question, answers):
            continue
        section = by_title.get(question.section)
        if section is None:
            section = {"title": question.section, "items": []}
            by_title[question.section] = section
            sections.append(section)
        section["items"].append(
            {
                "id": question.id,
                "label": question.text,
                "value": _format_answer(question, answers[question.id]),
            }
        )
    return {
        "kind": "summary",
        "sections": sections,
        "warnings": legacy_review_warnings(answers),
    }


def _next_question(contract: Contract, answers: dict[str, Any]) -> Question | None:
    return next(
        (
            question
            for question in _visible_questions(contract, answers)
            if question.id not in answers
        ),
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
    visible = _visible_questions(contract, cleaned)
    index = next(
        index
        for index, question in enumerate(visible)
        if question.id == current.id
    )
    previous = visible[max(0, index - 1)]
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
