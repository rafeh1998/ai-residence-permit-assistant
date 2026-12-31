"""Domain tests for the legacy review placeholder."""

from backend.review import legacy_review_warnings

WARNING_TEXT = "Your case needs advisor review. This is a dummy warning for the prototype."


def test_clean_answers_have_no_warning():
    assert legacy_review_warnings(
        {
            "study_change_flag": False,
            "blocked_account_ok": True,
        }
    ) == []


def test_study_change_has_warning():
    assert legacy_review_warnings(
        {
            "study_change_flag": True,
            "blocked_account_ok": True,
        }
    ) == [{"id": "legacy_review", "message": WARNING_TEXT}]


def test_missing_blocked_account_has_warning():
    assert legacy_review_warnings(
        {
            "study_change_flag": False,
            "blocked_account_ok": False,
        }
    ) == [{"id": "legacy_review", "message": WARNING_TEXT}]
