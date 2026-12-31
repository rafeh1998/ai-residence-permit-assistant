"""Legacy review placeholder until the real review rules are implemented."""

from __future__ import annotations

from typing import Any

WARNING_TEXT = "Your case needs advisor review. This is a dummy warning for the prototype."


def legacy_review_warnings(answers: dict[str, Any]) -> list[dict[str, str]]:
    if answers.get("study_change_flag") is True or answers.get("blocked_account_ok") is False:
        return [{"id": "legacy_review", "message": WARNING_TEXT}]
    return []
