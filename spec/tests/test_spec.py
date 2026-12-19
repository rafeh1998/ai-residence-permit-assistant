import json
from pathlib import Path

SPEC = Path(__file__).resolve().parent.parent

QUESTIONS = [
    ("full_name", "text", True),
    ("city", "text", True),
    ("study_change_flag", "boolean", True),
    ("blocked_account_ok", "boolean", True),
]

FIELD_MAP = {
    "full_name": "Antragsteller_Name",
    "city": "Auslaenderbehoerde_Ort",
    "blocked_account_ok": "Finanzierung_Vorhanden",
    "study_change_flag": None,
}


def load(name):
    with (SPEC / name).open(encoding="utf-8") as f:
        return json.load(f)


def test_questions_have_exactly_four_items_in_order():
    ids = [q["id"] for q in load("questions.json")]
    assert ids == [q[0] for q in QUESTIONS]


def test_questions_have_text_type_and_required():
    for q in load("questions.json"):
        assert isinstance(q["text"], str) and q["text"]
        assert q["type"] in {"text", "boolean"}
        assert isinstance(q["required"], bool)


def test_city_defaults_to_darmstadt():
    city = next(q for q in load("questions.json") if q["id"] == "city")
    assert city.get("default") == "Darmstadt"


def test_field_map_matches_darmstadt_pdf_fields():
    field_map = load("field_map.json")
    for qid, pdf_field in FIELD_MAP.items():
        assert qid in field_map
        assert field_map[qid] == pdf_field


def test_clean_answers_do_not_trigger_warning():
    answers = load("test_clean.json")
    assert answers["study_change_flag"] is False
    assert answers["blocked_account_ok"] is True
    assert not warning(answers)


def test_warning_answers_trigger_warning():
    answers = load("test_warning.json")
    assert warning(answers)


def warning(answers):
    return bool(answers["study_change_flag"]) or not answers["blocked_account_ok"]
