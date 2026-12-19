"""TDD tests for the deterministic step engine."""

from step_engine import next_step

WARNING_TEXT = "Your case needs advisor review. This is a dummy warning for the prototype."


def test_empty_answers_ask_full_name():
    result = next_step({})
    assert result["next_question"]["id"] == "full_name"
    assert result["next_question"]["text"] == "What is your full name?"
    assert result["is_complete"] is False
    assert result["confidence_warning"] is False
    assert result["warning_message"] is None


def test_full_name_present_asks_city():
    result = next_step({"full_name": "Ada Lovelace"})
    assert result["next_question"]["id"] == "city"
    assert result["next_question"]["text"] == "Which city are you applying in?"
    assert result["is_complete"] is False


def test_city_default_is_darmstadt_in_question_order():
    result = next_step({"full_name": "Ada Lovelace", "city": "Darmstadt"})
    assert result["next_question"]["id"] == "study_change_flag"
    assert result["next_question"]["text"] == "Did you change your study program?"


def test_all_four_answered_is_complete():
    answers = {
        "full_name": "Ada Lovelace",
        "city": "Darmstadt",
        "study_change_flag": False,
        "blocked_account_ok": True,
    }
    result = next_step(answers)
    assert result["is_complete"] is True
    assert result["next_question"] is None


def test_clean_case_has_no_warning():
    answers = {
        "full_name": "Ada Lovelace",
        "city": "Darmstadt",
        "study_change_flag": False,
        "blocked_account_ok": True,
    }
    result = next_step(answers)
    assert result["confidence_warning"] is False
    assert result["warning_message"] is None


def test_study_change_true_warns_but_flow_continues():
    answers = {"full_name": "Ada Lovelace", "study_change_flag": True}
    result = next_step(answers)
    assert result["confidence_warning"] is True
    assert result["warning_message"] == WARNING_TEXT
    assert result["next_question"]["id"] == "city"
    assert result["is_complete"] is False


def test_blocked_account_false_warns():
    answers = {
        "full_name": "Ada Lovelace",
        "city": "Darmstadt",
        "study_change_flag": False,
        "blocked_account_ok": False,
    }
    result = next_step(answers)
    assert result["confidence_warning"] is True
    assert result["warning_message"] == WARNING_TEXT
    assert result["is_complete"] is True
    assert result["next_question"] is None
