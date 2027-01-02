"""Pure answer validation shared by the flow, summary, review, and PDF."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from backend.spec import Contract, Question

_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _message(question: Question, detail: str) -> str:
    return f"{question.text} {detail}"


def _required_message(question: Question) -> str:
    return _message(question, "Answer is required.")


def _entry_count(count: int) -> str:
    return f"{count} {'entry' if count == 1 else 'entries'}"


def is_visible(question: Question, answers: dict[str, Any]) -> bool:
    condition = question.show_if
    if condition is None:
        return True
    trigger = condition["question"]
    if trigger not in answers:
        return False
    answer = answers[trigger]
    if "equals" in condition:
        return answer == condition["equals"]
    return answer in condition["in"]


def normalize_answer(question: Question, value: Any) -> Any:
    if question.type in {"text", "date"} and isinstance(value, str):
        return value.strip()
    return value


def _validate_text(question: Question, value: Any) -> list[str]:
    if not isinstance(value, str):
        return [_message(question, "Answer must be text.")]
    if not value.strip():
        if question.required:
            return [_required_message(question)]
        return [_message(question, "Answer cannot be empty or only spaces.")]
    return []


def _validate_date(question: Question, value: Any) -> list[str]:
    if isinstance(value, str) and not value.strip():
        if question.required:
            return [_required_message(question)]
        return [_message(question, "Answer cannot be empty or only spaces.")]
    if not isinstance(value, str) or not _DATE_PATTERN.match(value):
        return [_message(question, "Enter a real date as YYYY-MM-DD.")]
    try:
        date.fromisoformat(value)
    except ValueError:
        return [_message(question, "Enter a real date as YYYY-MM-DD.")]
    return []


def _validate_choice(question: Question, value: Any) -> list[str]:
    allowed = {choice["value"] for choice in question.choices}
    if not isinstance(value, str) or value not in allowed:
        return [_message(question, "Choose one of the offered options.")]
    return []


def _validate_multichoice(question: Question, value: Any) -> list[str]:
    if not isinstance(value, list):
        return [_message(question, "Answer must be a list of options.")]
    if question.required and not value:
        return [_required_message(question)]
    allowed = {choice["value"] for choice in question.choices}
    errors: list[str] = []
    seen: set[str] = set()
    repeated: list[str] = []
    for item in value:
        if not isinstance(item, str) or item not in allowed:
            errors.append(
                _message(
                    question,
                    f'Choose only offered options; "{item}" is not offered.',
                )
            )
        elif item in seen and item not in repeated:
            repeated.append(item)
        elif isinstance(item, str):
            seen.add(item)
    for item in repeated:
        errors.append(
            _message(
                question,
                f'Choose each option only once; "{item}" is repeated.',
            )
        )
    return errors


def _validate_text_list(question: Question, value: Any) -> list[str]:
    if not isinstance(value, list):
        return [_message(question, "Answer must be a list of entries.")]
    if question.required and not value:
        return [_required_message(question)]
    errors: list[str] = []
    if question.min_items and len(value) < question.min_items:
        errors.append(
            _message(question, f"Enter at least {_entry_count(question.min_items)}.")
        )
    if question.max_items is not None and len(value) > question.max_items:
        errors.append(
            _message(question, f"Enter no more than {_entry_count(question.max_items)}.")
        )
    for index, item in enumerate(value):
        if not isinstance(item, str):
            errors.append(
                _message(question, f"Entry {index + 1} must be text.")
            )
        elif not item.strip():
            errors.append(
                _message(
                    question,
                    f"Entry {index + 1} cannot be empty or only spaces.",
                )
            )
    return errors


def _validate_record_list(question: Question, value: Any) -> list[str]:
    if not isinstance(value, list):
        return [_message(question, "Answer must be a list of entries.")]
    if question.required and not value:
        return [_required_message(question)]
    errors: list[str] = []
    if question.min_items and len(value) < question.min_items:
        errors.append(
            _message(question, f"Enter at least {_entry_count(question.min_items)}.")
        )
    if question.max_items is not None and len(value) > question.max_items:
        errors.append(
            _message(question, f"Enter no more than {_entry_count(question.max_items)}.")
        )
    for index, item in enumerate(value):
        entry_number = index + 1
        if not isinstance(item, dict):
            errors.append(
                _message(question, f"Entry {entry_number} must include details.")
            )
            continue
        for key in item:
            if key not in question.item_fields:
                errors.append(
                    _message(
                        question,
                        f'Entry {entry_number} has unexpected detail "{key}".',
                    )
                )
        for field_id, field_question in question.item_fields.items():
            if field_id not in item:
                if field_question.required:
                    errors.append(
                        _message(
                            question,
                            f"Entry {entry_number}: {_required_message(field_question)}",
                        )
                    )
                continue
            for error in validate_answer(field_question, item[field_id]):
                errors.append(
                    _message(question, f"Entry {entry_number}: {error}")
                )
    return errors


def validate_answer(question: Question, value: Any) -> list[str]:
    if question.type == "text":
        return _validate_text(question, value)
    if question.type == "date":
        return _validate_date(question, value)
    if question.type == "boolean":
        if not isinstance(value, bool):
            return [_message(question, "Answer must be yes or no.")]
        return []
    if question.type == "choice":
        return _validate_choice(question, value)
    if question.type == "multichoice":
        return _validate_multichoice(question, value)
    if question.type == "text_list":
        return _validate_text_list(question, value)
    if question.type == "record_list":
        return _validate_record_list(question, value)
    return []


def validate_answers(contract: Contract, answers: dict[str, Any]) -> dict[str, list[str]]:
    """Return every problem for the complete set of answers."""
    errors: dict[str, list[str]] = {}
    known_ids = {question.id for question in contract.questions}
    for question in contract.questions:
        if not is_visible(question, answers):
            continue
        if question.id not in answers:
            if question.required:
                errors[question.id] = [_required_message(question)]
            continue
        question_errors = validate_answer(question, answers[question.id])
        if question_errors:
            errors[question.id] = question_errors
    for question_id in answers:
        if question_id not in known_ids:
            errors[question_id] = [
                f'"{question_id}" is not a question in this application.'
            ]
    return errors
