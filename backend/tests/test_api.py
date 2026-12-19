"""TDD tests for the FastAPI endpoints."""

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)

WARNING_TEXT = "Your case needs advisor review. This is a dummy warning for the prototype."


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_next_step_empty_answers():
    response = client.post(
        "/next-step",
        json={"session_id": "s1", "current_answers": {}},
    )
    assert response.status_code == 200
    assert response.json() == {
        "next_question": {"id": "full_name", "text": "What is your full name?"},
        "is_complete": False,
        "confidence_warning": False,
        "warning_message": None,
    }


def test_next_step_partial_answers():
    response = client.post(
        "/next-step",
        json={"session_id": "s1", "current_answers": {"full_name": "Ada Lovelace"}},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["next_question"]["id"] == "city"
    assert body["is_complete"] is False


def test_next_step_complete_with_warning():
    response = client.post(
        "/next-step",
        json={
            "session_id": "s1",
            "current_answers": {
                "full_name": "Ada Lovelace",
                "city": "Darmstadt",
                "study_change_flag": True,
                "blocked_account_ok": True,
            },
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "next_question": None,
        "is_complete": True,
        "confidence_warning": True,
        "warning_message": WARNING_TEXT,
    }
