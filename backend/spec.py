"""Load the runtime question contract from the shared spec files."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
QUESTIONS_PATH = REPO_ROOT / "spec" / "questions.json"
FIELD_MAP_PATH = REPO_ROOT / "spec" / "field_maps" / "darmstadt.json"

LEGACY_QUESTION_IDS = (
    "full_name",
    "city",
    "study_change_flag",
    "blocked_account_ok",
)

DEMO_QUESTION_IDS = ("full_name", "city")

DEFAULT_SECTION = "Application details"

_PRESET_FILES = (
    ("clean", "Clean Student", "test_clean.json"),
    ("warning", "Program Change Warning", "test_warning.json"),
)


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    type: str
    required: bool
    default: Any = None
    choices: tuple[dict[str, str], ...] = ()
    min_items: int = 0
    max_items: int | None = None
    item_fields: dict[str, "Question"] = field(default_factory=dict)
    show_if: dict[str, Any] | None = None
    section: str = DEFAULT_SECTION


@dataclass(frozen=True)
class Preset:
    id: str
    label: str
    answers: dict[str, Any]


@dataclass(frozen=True)
class Contract:
    version: str
    questions: tuple[Question, ...]
    field_map: dict[str, Any]
    presets: tuple[Preset, ...]

    def question(self, question_id: str) -> Question:
        for question in self.questions:
            if question.id == question_id:
                return question
        raise KeyError(question_id)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _build_question(
    raw: dict[str, Any],
    inherited_show_if: dict[str, Any] | None = None,
    fallback_id: str = "",
    inherited_section: str = DEFAULT_SECTION,
) -> Question:
    show_if = raw.get("show_if")
    if show_if is None:
        show_if = inherited_show_if
    return Question(
        id=raw.get("id", fallback_id),
        text=raw["text"],
        type=raw["type"],
        required=raw["required"],
        default=raw.get("default"),
        choices=tuple(raw.get("choices", ())),
        min_items=raw.get("min_items", 0),
        max_items=raw.get("max_items"),
        item_fields={
            field_id: _build_question(field_raw, fallback_id=field_id)
            for field_id, field_raw in raw.get("item_fields", {}).items()
        },
        show_if=show_if,
        section=raw.get("section") or inherited_section,
    )


def _flatten_questions(nodes: list[dict[str, Any]]) -> tuple[Question, ...]:
    questions = []
    for node in nodes:
        if "questions" in node:
            title = node.get("title", DEFAULT_SECTION)
            for child in node["questions"]:
                questions.append(
                    _build_question(
                        child,
                        node.get("show_if"),
                        inherited_section=title,
                    )
                )
        else:
            questions.append(_build_question(node))
    return tuple(questions)


def _load_contract(questions: tuple[Question, ...]) -> Contract:
    raw_field_map = _load_json(FIELD_MAP_PATH)
    active_ids = {question.id for question in questions}
    field_map = {
        question.id: raw_field_map[question.id]
        for question in questions
        if raw_field_map.get(question.id)
    }

    presets = tuple(
        Preset(
            id=preset_id,
            label=label,
            answers={
                question_id: value
                for question_id, value in fixture.items()
                if question_id in active_ids
            },
        )
        for preset_id, label, filename in _PRESET_FILES
        for fixture in (_load_json(REPO_ROOT / "spec" / filename),)
    )

    digest = hashlib.sha256(
        QUESTIONS_PATH.read_bytes() + FIELD_MAP_PATH.read_bytes()
    ).hexdigest()[:12]

    return Contract(
        version=digest,
        questions=questions,
        field_map=field_map,
        presets=presets,
    )


def load_contract() -> Contract:
    """Return the full contract-v2 question set flattened in spec order."""
    return _load_contract(_flatten_questions(_load_json(QUESTIONS_PATH)))


def load_runtime_contract() -> Contract:
    """Return the full real question set without the two demo questions."""
    contract = load_contract()
    questions = tuple(
        question
        for question in contract.questions
        if question.id not in DEMO_QUESTION_IDS
    )
    return _load_contract(questions)
