"""Domain tests for the stateless runtime flow."""

import pytest

from backend.flow import (
    FlowValidationError,
    QuestionNotFoundError,
    accept_answer,
    go_back,
    open_flow,
    show_question_for_edit,
)
from backend.spec import load_runtime_contract


def test_open_flow_returns_the_first_question():
    contract = load_runtime_contract()

    result = open_flow(contract, {})

    assert result["screen"]["kind"] == "question"
    assert result["screen"]["question"]["id"] == "full_name"
    assert result["screen"]["mode"] == "normal"
    assert result["screen"]["progress"] == {"answered": 0, "number": 1, "total": 4}
    assert result["answers"] == {}


def test_accepting_a_text_answer_returns_the_next_question():
    contract = load_runtime_contract()

    result = accept_answer(contract, {}, "full_name", "  Ada Lovelace  ")

    assert result["answers"]["full_name"] == "Ada Lovelace"
    assert result["screen"]["question"]["id"] == "city"


def test_unknown_and_inactive_answers_are_dropped():
    contract = load_runtime_contract()

    result = open_flow(contract, {"unknown": "value", "full_name": "Ada Lovelace"})

    assert result["answers"] == {"full_name": "Ada Lovelace"}
    assert result["screen"]["question"]["id"] == "city"


def test_accept_rejects_invalid_answer_with_field_error():
    contract = load_runtime_contract()

    with pytest.raises(FlowValidationError) as error:
        accept_answer(contract, {}, "full_name", "   ")

    assert error.value.field_errors == {
        "full_name": ["What is your full name? Answer is required."]
    }


def test_accept_rejects_unknown_question():
    contract = load_runtime_contract()

    with pytest.raises(QuestionNotFoundError):
        accept_answer(contract, {}, "unknown", "value")


def test_complete_answers_return_summary():
    contract = load_runtime_contract()
    answers = {
        "full_name": "Ada Lovelace",
        "city": "Darmstadt",
        "study_change_flag": False,
        "blocked_account_ok": True,
    }

    result = open_flow(contract, answers)

    assert result["screen"]["kind"] == "summary"
    assert result["screen"]["warnings"] == []
    assert [item["id"] for item in result["screen"]["items"]] == [
        "full_name",
        "city",
        "study_change_flag",
        "blocked_account_ok",
    ]
    assert result["screen"]["items"][2]["value"] == "No"


def test_summary_keeps_legacy_warning():
    contract = load_runtime_contract()
    answers = {
        "full_name": "Ada Lovelace",
        "city": "Darmstadt",
        "study_change_flag": True,
        "blocked_account_ok": True,
    }

    result = open_flow(contract, answers)

    assert result["screen"]["kind"] == "summary"
    assert result["screen"]["warnings"][0]["id"] == "legacy_review"


def test_back_returns_previous_question():
    contract = load_runtime_contract()
    answers = {"full_name": "Ada Lovelace", "city": "Darmstadt"}

    result = go_back(contract, answers, "study_change_flag")

    assert result["screen"]["kind"] == "question"
    assert result["screen"]["question"]["id"] == "city"


def test_edit_returns_question_with_the_accepted_answer():
    contract = load_runtime_contract()
    answers = {"full_name": "Ada Lovelace", "city": "Darmstadt"}

    result = show_question_for_edit(contract, answers, "full_name")

    assert result["screen"]["kind"] == "question"
    assert result["screen"]["mode"] == "edit"
    assert result["screen"]["answer"] == "Ada Lovelace"


def test_accept_edit_returns_summary_when_no_questions_remain():
    contract = load_runtime_contract()
    answers = {
        "full_name": "Ada Lovelace",
        "city": "Darmstadt",
        "study_change_flag": False,
        "blocked_account_ok": True,
    }

    result = accept_answer(contract, answers, "city", "Frankfurt", mode="edit")

    assert result["answers"]["city"] == "Frankfurt"
    assert result["screen"]["kind"] == "summary"
