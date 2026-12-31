"""Load the runtime question contract from the shared spec files."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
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


def load_runtime_contract() -> Contract:
    """Return the legacy runtime view while all data still comes from spec/."""
    raw_questions = _load_json(QUESTIONS_PATH)
    active_ids = set(LEGACY_QUESTION_IDS)
    raw_by_id = {
        node["id"]: node
        for node in raw_questions
        if node.get("id") in active_ids
    }

    questions = tuple(
        Question(
            id=raw_by_id[question_id]["id"],
            text=raw_by_id[question_id]["text"],
            type=raw_by_id[question_id]["type"],
            required=raw_by_id[question_id]["required"],
            default=raw_by_id[question_id].get("default"),
        )
        for question_id in LEGACY_QUESTION_IDS
    )

    raw_field_map = _load_json(FIELD_MAP_PATH)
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
                question_id: fixture[question_id]
                for question_id in LEGACY_QUESTION_IDS
                if question_id in fixture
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
