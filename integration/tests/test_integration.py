"""TDD tests for the integrated FastAPI app (UI + step engine + PDF)."""

import io

from fastapi.testclient import TestClient
from pypdf import PdfReader

from main import app

client = TestClient(app)

CLEAN_ANSWERS = {
    "full_name": "Ada Lovelace",
    "city": "Darmstadt",
    "study_change_flag": False,
    "blocked_account_ok": True,
}

WARNING_ANSWERS = {
    "full_name": "Grace Hopper",
    "city": "Darmstadt",
    "study_change_flag": True,
    "blocked_account_ok": True,
}

WARNING_TEXT = "Your case needs advisor review. This is a dummy warning for the prototype."


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_next_step_empty_answers_returns_full_name():
    response = client.post(
        "/next-step",
        json={"session_id": "s1", "current_answers": {}},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["next_question"]["id"] == "full_name"
    assert body["is_complete"] is False


def test_next_step_accepts_frontend_answers_key():
    response = client.post(
        "/next-step",
        json={"session_id": "s1", "answers": {"full_name": "Ada Lovelace"}},
    )
    assert response.status_code == 200
    assert response.json()["next_question"]["id"] == "city"


def test_full_flow_reaches_complete():
    answers = {}
    for _ in range(10):
        body = client.post(
            "/next-step",
            json={"session_id": "s1", "current_answers": answers},
        ).json()
        if body["is_complete"]:
            break
        answers[body["next_question"]["id"]] = "x"
    assert body["is_complete"] is True
    assert body["next_question"] is None


def test_clean_flow_has_no_warning():
    body = client.post(
        "/next-step",
        json={"session_id": "s1", "current_answers": CLEAN_ANSWERS},
    ).json()
    assert body["is_complete"] is True
    assert body["confidence_warning"] is False
    assert body["warning_message"] is None


def test_warning_flow_raises_warning_and_stays_complete():
    body = client.post(
        "/next-step",
        json={"session_id": "s1", "current_answers": WARNING_ANSWERS},
    ).json()
    assert body["is_complete"] is True
    assert body["confidence_warning"] is True
    assert body["warning_message"] == WARNING_TEXT


def test_generate_pdf_returns_downloadable_pdf():
    response = client.post(
        "/generate-pdf",
        json={"session_id": "test-session", "answers": CLEAN_ANSWERS},
    )
    assert response.status_code == 200
    body = response.json()
    assert "download_url" in body
    assert body["download_url"].startswith("/downloads/")

    download = client.get(body["download_url"])
    assert download.status_code == 200
    assert download.content.startswith(b"%PDF")


def test_generated_pdf_contains_filled_fields():
    response = client.post(
        "/generate-pdf",
        json={"session_id": "test-session-fields", "answers": CLEAN_ANSWERS},
    )
    download = client.get(response.json()["download_url"])
    reader = PdfReader(io.BytesIO(download.content))
    fields = reader.get_fields()
    assert fields["Antragsteller_Name"]["/V"] == CLEAN_ANSWERS["full_name"]
    assert fields["Finanzierung_Vorhanden"]["/V"] == "Yes"


def test_downloads_rejects_path_traversal():
    response = client.get("/downloads/..%2F..%2Fapp.py")
    assert response.status_code == 404


def test_frontend_index_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Residence Permit Assistant" in response.text
    assert "Start" in response.text
