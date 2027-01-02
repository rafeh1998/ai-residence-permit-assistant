"""Contract tests for the typed baseline API."""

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


def test_bootstrap_returns_version_and_presets():
    response = client.get("/api/bootstrap")

    assert response.status_code == 200
    body = response.json()
    assert len(body["version"]) == 12
    assert [preset["id"] for preset in body["presets"]] == ["clean", "warning"]
    assert body["presets"][0]["label"] == "Clean Student"
    assert set(body["presets"][0]["answers"]) == set(CLEAN_ANSWERS)


def test_validate_answer_returns_validation_result():
    valid = client.post(
        "/api/validate-answer",
        json={"question_id": "full_name", "value": "Ada Lovelace"},
    )
    invalid = client.post(
        "/api/validate-answer",
        json={"question_id": "full_name", "value": "  "},
    )

    assert valid.status_code == 200
    assert valid.json() == {"valid": True, "errors": []}
    assert invalid.status_code == 200
    assert invalid.json() == {
        "valid": False,
        "errors": ["What is your full name? Answer is required."],
    }


def test_validate_unknown_question_returns_typed_error():
    response = client.post(
        "/api/validate-answer",
        json={"question_id": "missing", "value": "value"},
    )

    assert response.status_code == 404
    assert response.json() == {
        "message": "Question not found.",
        "field_errors": {},
    }


def test_flow_open_returns_first_question():
    response = client.post("/api/flow", json={"answers": {}, "action": {"kind": "open"}})

    assert response.status_code == 200
    body = response.json()
    assert body["answers"] == {}
    assert body["screen"]["kind"] == "question"
    assert body["screen"]["question"]["id"] == "full_name"
    assert body["screen"]["mode"] == "normal"


def test_flow_accept_returns_next_question_and_cleaned_answers():
    response = client.post(
        "/api/flow",
        json={
            "answers": {"unknown": "dropped"},
            "action": {
                "kind": "accept",
                "question_id": "full_name",
                "value": "  Ada Lovelace  ",
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answers"] == {"full_name": "Ada Lovelace"}
    assert body["screen"]["question"]["id"] == "city"


def test_flow_accept_invalid_answer_returns_typed_field_errors():
    response = client.post(
        "/api/flow",
        json={
            "answers": {},
            "action": {
                "kind": "accept",
                "question_id": "full_name",
                "value": " ",
            },
        },
    )

    assert response.status_code == 422
    assert response.json() == {
        "message": "Answer validation failed.",
        "field_errors": {"full_name": ["What is your full name? Answer is required."]},
    }


def test_flow_back_returns_previous_question():
    response = client.post(
        "/api/flow",
        json={
            "answers": {"full_name": "Ada Lovelace", "city": "Darmstadt"},
            "action": {"kind": "back", "question_id": "study_change_flag"},
        },
    )

    assert response.status_code == 200
    assert response.json()["screen"]["question"]["id"] == "city"


def test_flow_edit_and_accept_edit_return_to_summary():
    opened = client.post(
        "/api/flow",
        json={
            "answers": CLEAN_ANSWERS,
            "action": {"kind": "edit", "question_id": "city"},
        },
    )
    saved = client.post(
        "/api/flow",
        json={
            "answers": CLEAN_ANSWERS,
            "action": {
                "kind": "accept_edit",
                "question_id": "city",
                "value": "Frankfurt",
            },
        },
    )

    assert opened.json()["screen"]["mode"] == "edit"
    assert saved.json()["answers"]["city"] == "Frankfurt"
    assert saved.json()["screen"]["kind"] == "summary"


def test_flow_complete_returns_summary_with_legacy_warning():
    answers = {**CLEAN_ANSWERS, "study_change_flag": True}

    response = client.post(
        "/api/flow",
        json={"answers": answers, "action": {"kind": "open"}},
    )

    assert response.status_code == 200
    screen = response.json()["screen"]
    assert screen["kind"] == "summary"
    assert screen["warnings"][0]["id"] == "legacy_review"


def test_pdf_endpoint_returns_pdf_without_a_download_url():
    response = client.post("/api/pdf", json={"answers": CLEAN_ANSWERS})

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "residence-permit-form.pdf" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF")
    fields = PdfReader(io.BytesIO(response.content)).get_fields() or {}
    assert fields["Antragsteller_Name"]["/V"] == "Ada Lovelace"


def test_pdf_endpoint_rejects_incomplete_answers_with_typed_error():
    response = client.post("/api/pdf", json={"answers": {"full_name": "Ada Lovelace"}})

    assert response.status_code == 422
    assert response.json()["message"] == "Answer validation failed."
    assert "city" in response.json()["field_errors"]


def test_validate_answer_uses_full_contract_rules_and_messages():
    valid = client.post(
        "/api/validate-answer",
        json={"question_id": "birth_date", "value": "2024-02-29"},
    )
    invalid = client.post(
        "/api/validate-answer",
        json={"question_id": "birth_date", "value": "2023-02-29"},
    )
    repeated = client.post(
        "/api/validate-answer",
        json={"question_id": "documents_ready", "value": ["passport", "passport"]},
    )

    assert valid.json() == {"valid": True, "errors": []}
    assert invalid.json()["valid"] is False
    assert "What is your date of birth?" in invalid.json()["errors"][0]
    assert repeated.json()["valid"] is False
    assert "only once" in repeated.json()["errors"][0]


def test_pdf_final_check_reports_all_problems_and_unknown_answers():
    response = client.post(
        "/api/pdf",
        json={
            "answers": {
                "full_name": "Ada Lovelace",
                "not_a_question": "value",
            }
        },
    )

    assert response.status_code == 422
    field_errors = response.json()["field_errors"]
    assert set(field_errors) == {
        "city",
        "study_change_flag",
        "blocked_account_ok",
        "not_a_question",
    }


def test_pdf_final_check_message_matches_step_check_message():
    step = client.post(
        "/api/validate-answer",
        json={"question_id": "full_name", "value": "  "},
    )
    final = client.post(
        "/api/pdf",
        json={"answers": {"full_name": " "}},
    )

    assert step.json()["errors"] == final.json()["field_errors"]["full_name"]


def test_invalid_request_body_uses_the_typed_error_shape():
    response = client.post("/api/flow", json={"answers": {}, "action": {"kind": "unknown"}})

    assert response.status_code == 422
    assert response.json()["message"] == "Request validation failed."
    assert response.json()["field_errors"]
