"""Domain tests for the stateless runtime flow."""

import json
from pathlib import Path

import pytest

from backend.flow import (
    FlowValidationError,
    QuestionNotFoundError,
    accept_answer,
    go_back,
    open_flow,
    show_question_for_edit,
)
from backend.spec import load_contract, load_runtime_contract


def full_answers() -> dict:
    path = Path(__file__).resolve().parents[2] / "spec" / "test_clean.json"
    answers = json.loads(path.read_text(encoding="utf-8"))
    answers.pop("full_name", None)
    answers.pop("city", None)
    return answers


def test_open_flow_returns_the_first_runtime_question():
    contract = load_runtime_contract()

    result = open_flow(contract, {})

    assert result["screen"]["kind"] == "question"
    assert result["screen"]["question"]["id"] == "study_change_flag"
    assert result["screen"]["mode"] == "normal"
    assert result["screen"]["progress"] == {
        "answered": 0,
        "number": 1,
        "section": "Application details",
    }
    assert "total" not in result["screen"]["progress"]
    assert result["answers"] == {}


def test_runtime_questions_keep_the_two_warning_questions_and_drop_the_demo_ones():
    contract = load_runtime_contract()
    ids = [question.id for question in contract.questions]

    assert ids[:2] == ["study_change_flag", "blocked_account_ok"]
    assert "full_name" not in ids
    assert "city" not in ids
    assert len(ids) == len(load_contract().questions) - 2


def test_question_payload_exposes_answer_controls_for_the_frontend():
    contract = load_runtime_contract()

    result = open_flow(contract, {"study_change_flag": False, "blocked_account_ok": True})
    question = result["screen"]["question"]

    assert question["id"] == "family_name"
    assert question["section"] == "Personal details"

    purpose = contract.question("purpose_of_stay")
    assert [choice["label"] for choice in purpose.choices][:2] == [
        "Study / education",
        "Former German citizen",
    ]

    children = contract.question("children")
    assert children.max_items == 7
    assert children.item_fields["birth_date"].type == "date"


def test_accepting_a_text_answer_returns_the_next_question():
    contract = load_runtime_contract()

    result = accept_answer(contract, {}, "family_name", "  Yilmaz  ")

    assert result["answers"]["family_name"] == "Yilmaz"
    assert result["screen"]["question"]["id"] == "study_change_flag"


def test_unknown_and_inactive_answers_are_dropped():
    contract = load_runtime_contract()

    result = open_flow(
        contract,
        {"unknown": "value", "full_name": "Ada Lovelace", "family_name": "Yilmaz"},
    )

    assert result["answers"] == {"family_name": "Yilmaz"}
    assert result["screen"]["question"]["id"] == "study_change_flag"


def test_accept_rejects_invalid_answer_with_field_error():
    contract = load_runtime_contract()

    with pytest.raises(FlowValidationError) as error:
        accept_answer(contract, {}, "family_name", "   ")

    assert error.value.field_errors == {
        "family_name": ["What is your family name? Answer is required."]
    }


def test_accept_rejects_unknown_question():
    contract = load_runtime_contract()

    with pytest.raises(QuestionNotFoundError):
        accept_answer(contract, {}, "unknown", "value")


def test_questions_that_do_not_apply_are_skipped():
    contract = load_runtime_contract()

    result = accept_answer(
        contract,
        {"study_change_flag": False},
        "blocked_account_ok",
        False,
    )

    assert result["screen"]["question"]["id"] == "family_name"
    assert result["answers"] == {
        "study_change_flag": False,
        "blocked_account_ok": False,
    }


def test_progress_number_counts_only_the_questions_that_apply():
    contract = load_runtime_contract()

    result = open_flow(
        contract,
        {"study_change_flag": False, "blocked_account_ok": False},
    )

    assert result["screen"]["question"]["id"] == "family_name"
    assert result["screen"]["progress"] == {
        "answered": 2,
        "number": 3,
        "section": "Personal details",
    }


def test_answers_for_questions_that_no_longer_apply_are_ignored():
    contract = load_runtime_contract()
    answers = {
        "study_change_flag": False,
        "blocked_account_ok": False,
        "livelihood_source": "Stale blocked account answer",
    }

    result = accept_answer(contract, answers, "family_name", "Yilmaz")

    assert "livelihood_source" not in result["answers"]
    assert result["screen"]["question"]["id"] == "first_name"


def test_complete_answers_return_a_summary_grouped_by_section():
    contract = load_runtime_contract()

    result = open_flow(contract, full_answers())

    screen = result["screen"]
    assert screen["kind"] == "summary"
    assert screen["warnings"] == []
    sections = {section["title"]: section for section in screen["sections"]}
    assert list(sections)[0] == "Application details"
    assert "Personal details" in sections
    assert sections["Personal details"]["items"][0] == {
        "id": "family_name",
        "label": "What is your family name?",
        "value": "Yilmaz",
    }
    assert sections["Personal details"]["items"][3]["value"] == "14.05.2001"
    assert sections["Children"]["items"][0]["value"] == "None"


def test_summary_keeps_legacy_warning():
    contract = load_runtime_contract()
    answers = full_answers()
    answers["study_change_flag"] = True

    result = open_flow(contract, answers)

    assert result["screen"]["kind"] == "summary"
    assert result["screen"]["warnings"][0]["id"] == "legacy_review"


def test_back_returns_previous_visible_question():
    contract = load_runtime_contract()
    answers = {
        "study_change_flag": False,
        "blocked_account_ok": False,
        "family_name": "Yilmaz",
    }

    result = go_back(contract, answers, "first_name")

    assert result["screen"]["kind"] == "question"
    assert result["screen"]["question"]["id"] == "family_name"


def test_edit_returns_question_with_the_accepted_answer():
    contract = load_runtime_contract()
    answers = {"study_change_flag": False, "blocked_account_ok": False}

    result = show_question_for_edit(contract, answers, "family_name")

    assert result["screen"]["kind"] == "question"
    assert result["screen"]["mode"] == "edit"
    assert result["screen"]["answer"] is None


def test_accept_edit_returns_summary_when_no_questions_remain():
    contract = load_runtime_contract()
    answers = full_answers()

    result = accept_answer(contract, answers, "family_name", "Newname", mode="edit")

    assert result["answers"]["family_name"] == "Newname"
    assert result["screen"]["kind"] == "summary"
