"""Domain tests for answer validation."""

from backend.spec import load_runtime_contract
from backend.validation import validate_answer, validate_answers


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

    assert validate_answer(question, "   ") == ["Answer is required."]
    assert validate_answer(question, 42) == ["Answer must be text."]


def test_boolean_rejects_values_that_are_not_booleans():
    contract = load_runtime_contract()
    question = contract.question("study_change_flag")

    assert validate_answer(question, True) == []
    assert validate_answer(question, "true") == ["Answer must be yes or no."]


def test_validate_answers_reports_each_missing_required_question():
    contract = load_runtime_contract()

    errors = validate_answers(contract, {})

    assert errors == {
        "full_name": ["Answer is required."],
        "city": ["Answer is required."],
        "study_change_flag": ["Answer is required."],
        "blocked_account_ok": ["Answer is required."],
    }
