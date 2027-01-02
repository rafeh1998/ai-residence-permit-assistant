"""Domain tests for answer validation."""

import copy
import json
from dataclasses import replace
from pathlib import Path

from backend.flow import accept_answer, clean_answers
from backend.spec import load_contract, load_runtime_contract
from backend.validation import validate_answer, validate_answers


def full_answers() -> dict:
    path = Path(__file__).resolve().parents[2] / "spec" / "test_clean.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_required_text_accepts_and_trims_non_empty_text():
    contract = load_runtime_contract()
    question = contract.question("full_name")

    assert validate_answer(question, "  Ada Lovelace  ") == []
    assert (
        validate_answers(
            contract,
            {
                "full_name": "  Ada Lovelace  ",
                "city": "Darmstadt",
                "study_change_flag": False,
                "blocked_account_ok": True,
            },
        )
        == {}
    )


def test_required_text_rejects_blank_and_non_text_values():
    contract = load_runtime_contract()
    question = contract.question("full_name")

    assert validate_answer(question, "   ") == [
        "What is your full name? Answer is required."
    ]
    assert validate_answer(question, 42) == [
        "What is your full name? Answer must be text."
    ]


def test_boolean_rejects_values_that_are_not_booleans():
    contract = load_runtime_contract()
    question = contract.question("study_change_flag")

    assert validate_answer(question, True) == []
    assert validate_answer(question, "true") == [
        "Did you change your study program? Answer must be yes or no."
    ]


def test_validate_answers_reports_each_missing_required_question():
    contract = load_runtime_contract()

    errors = validate_answers(contract, {})

    assert errors == {
        "full_name": ["What is your full name? Answer is required."],
        "city": ["Which city are you applying in? Answer is required."],
        "study_change_flag": [
            "Did you change your study program? Answer is required."
        ],
        "blocked_account_ok": [
            "Is your blocked account proof ready? Answer is required."
        ],
    }


def test_full_contract_fixture_is_valid():
    assert validate_answers(load_contract(), full_answers()) == {}


def test_step_and_final_checks_use_the_same_message_for_the_same_problem():
    contract = load_contract()
    question = contract.question("full_name")
    step_errors = validate_answer(question, "   ")
    final_errors = validate_answers(contract, {"full_name": "   "})

    assert step_errors == final_errors["full_name"]


def test_all_problems_are_reported_together_in_order():
    contract = load_runtime_contract()

    errors = validate_answers(
        contract,
        {"full_name": " ", "city": 42, "study_change_flag": "yes"},
    )

    assert set(errors) == {"full_name", "city", "study_change_flag", "blocked_account_ok"}
    assert errors["city"] == ["Which city are you applying in? Answer must be text."]
    assert errors["study_change_flag"] == [
        "Did you change your study program? Answer must be yes or no."
    ]
    assert errors["blocked_account_ok"] == [
        "Is your blocked account proof ready? Answer is required."
    ]


def test_only_visible_required_questions_are_required_in_full_contract():
    contract = load_contract()
    errors = validate_answers(contract, {})

    assert "purpose_of_stay" in errors
    assert "full_name" in errors
    assert "study_programs" not in errors
    assert "universities" not in errors
    assert "partner_family_name" not in errors


def test_hidden_answers_are_ignored_and_left_out_of_cleaned_answers():
    contract = load_contract()
    answers = full_answers()
    answers["purpose_of_stay"] = "employment"
    answers["purpose_other_text"] = "ignored stale answer"
    answers["study_programs"] = ["ignored stale study"]
    answers["universities"] = ["ignored stale university"]

    assert validate_answers(contract, answers) == {}
    answers["unknown_later"] = "dropped later"
    cleaned = clean_answers(contract, answers)

    assert "purpose_other_text" not in cleaned
    assert "study_programs" not in cleaned
    assert "universities" not in cleaned
    assert "unknown_later" not in cleaned


def test_unknown_answers_are_reported_as_problems():
    contract = load_contract()
    answers = full_answers()
    answers["not_a_question"] = "value"

    errors = validate_answers(contract, answers)

    assert "not_a_question" in errors
    assert "is not a question" in errors["not_a_question"][0]


def test_optional_text_cannot_be_blank_or_only_spaces():
    contract = load_contract()
    question = contract.question("birth_name")

    assert validate_answer(question, "   ") == [
        "What is your birth name, if different? Answer cannot be empty or only spaces."
    ]


def test_dates_accept_only_real_calendar_dates_in_standard_format():
    contract = load_contract()
    question = contract.question("birth_date")

    assert validate_answer(question, "2024-02-29") == []
    assert validate_answer(question, "2023-02-29") == [
        "What is your date of birth? Enter a real date as YYYY-MM-DD."
    ]
    assert validate_answer(question, "2024-13-01") == [
        "What is your date of birth? Enter a real date as YYYY-MM-DD."
    ]
    assert validate_answer(question, "14.05.2001") == [
        "What is your date of birth? Enter a real date as YYYY-MM-DD."
    ]
    assert validate_answer(question, 20240514) == [
        "What is your date of birth? Enter a real date as YYYY-MM-DD."
    ]


def test_dates_follow_the_same_required_rule_as_text():
    contract = load_contract()
    question = contract.question("birth_date")

    assert validate_answer(question, "   ") == [
        "What is your date of birth? Answer is required."
    ]


def test_single_choice_must_match_an_offered_option():
    contract = load_contract()
    question = contract.question("gender")

    assert validate_answer(question, "weiblich") == []
    assert validate_answer(question, "divers") == [
        "What is your gender? Choose one of the offered options."
    ]
    assert validate_answer(question, 1) == [
        "What is your gender? Choose one of the offered options."
    ]


def test_multiple_choice_allows_only_offered_options_without_repeats():
    contract = load_contract()
    question = contract.question("documents_ready")

    assert validate_answer(question, ["passport", "rental_contract"]) == []
    assert validate_answer(question, ["passport", "nope"]) == [
        'What required documents do you already have? Choose only offered options; "nope" is not offered.'
    ]
    assert validate_answer(question, ["passport", "passport"]) == [
        'What required documents do you already have? Choose each option only once; "passport" is repeated.'
    ]
    assert validate_answer(question, "passport") == [
        "What required documents do you already have? Answer must be a list of options."
    ]


def test_text_list_checks_entry_count_and_non_blank_entries():
    contract = load_contract()
    question = contract.question("study_programs")

    assert validate_answer(question, ["Computer Science"]) == []
    assert validate_answer(question, []) == [
        "What study programs are you enrolled in or applying for? Answer is required."
    ]
    assert validate_answer(question, ["A", "B", "C", "D"]) == [
        "What study programs are you enrolled in or applying for? Enter no more than 3 entries."
    ]
    assert validate_answer(question, ["Computer Science", "  "]) == [
        "What study programs are you enrolled in or applying for? Entry 2 cannot be empty or only spaces."
    ]
    assert validate_answer(question, ["Computer Science", 3]) == [
        "What study programs are you enrolled in or applying for? Entry 2 must be text."
    ]
    assert validate_answer(question, "Computer Science") == [
        "What study programs are you enrolled in or applying for? Answer must be a list of entries."
    ]


def test_record_list_checks_count_entries_and_unexpected_details():
    contract = load_contract()
    question = contract.question("children")
    valid_child = {
        "family_name": "Yilmaz",
        "first_name": "Emre",
        "birth_date": "2024-02-29",
        "gender": "maennlich",
        "nationality": "Turkish",
        "residence": "Darmstadt",
    }

    assert validate_answer(question, [valid_child]) == []
    assert validate_answer(question, [valid_child] * 8) == [
        "List your children. Enter no more than 7 entries."
    ]
    assert validate_answer(question, ["not a group"]) == [
        "List your children. Entry 1 must include details."
    ]
    unexpected = {**valid_child, "nickname": "nope"}
    assert validate_answer(question, [unexpected]) == [
        'List your children. Entry 1 has unexpected detail "nickname".'
    ]
    bad_date = {**valid_child, "birth_date": "2023-02-29"}
    assert validate_answer(question, [bad_date]) == [
        "List your children. Entry 1: Date of birth Enter a real date as YYYY-MM-DD."
    ]
    bad_gender = {**valid_child, "gender": "other"}
    assert validate_answer(question, [bad_gender]) == [
        "List your children. Entry 1: Gender Choose one of the offered options."
    ]


def test_record_list_checks_missing_required_item_detail():
    contract = load_contract()
    children = contract.question("children")
    item_fields = copy.copy(children.item_fields)
    item_fields["family_name"] = replace(
        item_fields["family_name"], required=True
    )
    question = replace(children, item_fields=item_fields)

    errors = validate_answer(
        question,
        [
            {
                "first_name": "Emre",
                "birth_date": "2024-02-29",
                "gender": "maennlich",
                "nationality": "Turkish",
                "residence": "Darmstadt",
            }
        ],
    )

    assert errors == [
        "List your children. Entry 1: Family name Answer is required."
    ]


def test_record_list_checks_minimum_entry_count_when_configured():
    contract = load_contract()
    question = replace(contract.question("children"), min_items=1)

    assert validate_answer(question, []) == [
        "List your children. Enter at least 1 entry."
    ]


def test_step_accept_only_checks_the_answer_just_entered():
    contract = load_runtime_contract()
    answers = {"full_name": "   ", "city": "Darmstadt"}

    result = accept_answer(contract, answers, "study_change_flag", False)

    assert result["answers"]["study_change_flag"] is False
