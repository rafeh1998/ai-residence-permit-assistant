"""Deterministic rule-based step engine for the residence permit assistant."""

QUESTIONS = [
    {"id": "full_name", "text": "What is your full name?"},
    {"id": "city", "text": "Which city are you applying in?"},
    {"id": "study_change_flag", "text": "Did you change your study program?"},
    {"id": "blocked_account_ok", "text": "Is your blocked account proof ready?"},
]

WARNING_MESSAGE = "Your case needs advisor review. This is a dummy warning for the prototype."


def next_step(current_answers):
    """Return the first unanswered question and a dummy confidence warning."""
    answers = current_answers or {}
    next_question = next((q for q in QUESTIONS if q["id"] not in answers), None)
    confidence_warning = (
        answers.get("study_change_flag") is True
        or answers.get("blocked_account_ok") is False
    )
    return {
        "next_question": dict(next_question) if next_question else None,
        "is_complete": next_question is None,
        "confidence_warning": confidence_warning,
        "warning_message": WARNING_MESSAGE if confidence_warning else None,
    }
