"""Contract tests for the typed baseline API."""

import io
import json
from pathlib import Path

from fastapi.testclient import TestClient
from pypdf import PdfReader

from main import app

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parents[2]


def full_answers() -> dict:
    answers = json.loads(
        (REPO_ROOT / "spec" / "test_clean.json").read_text(encoding="utf-8")
    )
    answers.pop("full_name", None)
    answers.pop("city", None)
    return answers


CLEAN_ANSWERS = full_answers()


def test_bootstrap_returns_version_and_filtered_presets():
    response = client.get("/api/bootstrap")

    assert response.status_code == 200
    body = response.json()
    assert len(body["version"]) == 12
    assert [preset["id"] for preset in body["presets"]] == ["clean", "warning"]
    assert body["presets"][0]["label"] == "Clean Student"
    answers = body["presets"][0]["answers"]
    assert "family_name" in answers
    assert "study_change_flag" in answers
    assert "blocked_account_ok" in answers
    assert "full_name" not in answers
    assert "city" not in answers


def test_validate_answer_returns_validation_result():
    valid = client.post(
        "/api/validate-answer",
        json={"question_id": "family_name", "value": "Yilmaz"},
    )
    invalid = client.post(
        "/api/validate-answer",
        json={"question_id": "family_name", "value": "  "},
    )

    assert valid.status_code == 200
    assert valid.json() == {"valid": True, "errors": []}
    assert invalid.status_code == 200
    assert invalid.json() == {
        "valid": False,
        "errors": ["What is your family name? Answer is required."],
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


def test_flow_open_returns_the_first_real_question():
    response = client.post("/api/flow", json={"answers": {}, "action": {"kind": "open"}})

    assert response.status_code == 200
    body = response.json()
    assert body["answers"] == {}
    assert body["screen"]["kind"] == "question"
    assert body["screen"]["question"]["id"] == "study_change_flag"
    assert body["screen"]["question"]["section"] == "Application details"
    assert body["screen"]["mode"] == "normal"
    assert body["screen"]["progress"] == {
        "answered": 0,
        "number": 1,
        "section": "Application details",
    }


def test_flow_accept_returns_next_question_and_cleaned_answers():
    response = client.post(
        "/api/flow",
        json={
            "answers": {"unknown": "dropped", "full_name": "dropped demo"},
            "action": {
                "kind": "accept",
                "question_id": "family_name",
                "value": "  Yilmaz  ",
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["answers"] == {"family_name": "Yilmaz"}
    assert body["screen"]["question"]["id"] == "study_change_flag"


def test_flow_accept_invalid_answer_returns_typed_field_errors():
    response = client.post(
        "/api/flow",
        json={
            "answers": {},
            "action": {
                "kind": "accept",
                "question_id": "family_name",
                "value": " ",
            },
        },
    )

    assert response.status_code == 422
    assert response.json() == {
        "message": "Answer validation failed.",
        "field_errors": {"family_name": ["What is your family name? Answer is required."]},
    }


def test_flow_back_returns_previous_visible_question():
    response = client.post(
        "/api/flow",
        json={
            "answers": {
                "study_change_flag": False,
                "blocked_account_ok": False,
                "family_name": "Yilmaz",
            },
            "action": {"kind": "back", "question_id": "first_name"},
        },
    )

    assert response.status_code == 200
    assert response.json()["screen"]["question"]["id"] == "family_name"


def test_flow_edit_and_accept_edit_return_to_summary():
    opened = client.post(
        "/api/flow",
        json={
            "answers": CLEAN_ANSWERS,
            "action": {"kind": "edit", "question_id": "family_name"},
        },
    )
    saved = client.post(
        "/api/flow",
        json={
            "answers": CLEAN_ANSWERS,
            "action": {
                "kind": "accept_edit",
                "question_id": "family_name",
                "value": "Newname",
            },
        },
    )

    assert opened.json()["screen"]["mode"] == "edit"
    assert saved.json()["answers"]["family_name"] == "Newname"
    assert saved.json()["screen"]["kind"] == "summary"


def test_flow_complete_returns_grouped_summary_with_legacy_warning():
    answers = {**CLEAN_ANSWERS, "study_change_flag": True}

    response = client.post(
        "/api/flow",
        json={"answers": answers, "action": {"kind": "open"}},
    )

    assert response.status_code == 200
    screen = response.json()["screen"]
    assert screen["kind"] == "summary"
    assert screen["warnings"][0]["id"] == "legacy_review"
    sections = {section["title"]: section for section in screen["sections"]}
    personal = sections["Personal details"]["items"]
    assert personal[0]["value"] == "Yilmaz"
    assert personal[3]["value"] == "14.05.2001"
    assert sections["Children"]["items"][0]["value"] == "None"


def test_pdf_endpoint_returns_compatible_placeholder_pdf():
    response = client.post("/api/pdf", json={"answers": CLEAN_ANSWERS})

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "residence-permit-form.pdf" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF")
    fields = PdfReader(io.BytesIO(response.content)).get_fields() or {}
    assert fields["Antragsteller_Name"]["/V"] == "Ayse Yilmaz"
    assert fields["Finanzierung_Vorhanden"]["/V"] == "Yes"


def test_pdf_endpoint_ignores_the_old_demo_answers():
    response = client.post(
        "/api/pdf",
        json={"answers": {**CLEAN_ANSWERS, "full_name": "Old Demo", "city": "Old City"}},
    )

    assert response.status_code == 200


def test_pdf_endpoint_rejects_incomplete_answers_with_typed_error():
    response = client.post("/api/pdf", json={"answers": {"family_name": "Yilmaz"}})

    assert response.status_code == 422
    assert response.json()["message"] == "Answer validation failed."
    assert "study_change_flag" in response.json()["field_errors"]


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
                "family_name": "Yilmaz",
                "not_a_question": "value",
            }
        },
    )

    assert response.status_code == 422
    field_errors = response.json()["field_errors"]
    assert "study_change_flag" in field_errors
    assert "blocked_account_ok" in field_errors
    assert "not_a_question" in field_errors
    assert "full_name" not in field_errors
    assert "city" not in field_errors


def test_pdf_final_check_message_matches_step_check_message():
    step = client.post(
        "/api/validate-answer",
        json={"question_id": "family_name", "value": "  "},
    )
    final = client.post(
        "/api/pdf",
        json={"answers": {"family_name": " "}},
    )

    assert step.json()["errors"] == final.json()["field_errors"]["family_name"]


def test_invalid_request_body_uses_the_typed_error_shape():
    response = client.post("/api/flow", json={"answers": {}, "action": {"kind": "unknown"}})

    assert response.status_code == 422
    assert response.json()["message"] == "Request validation failed."
    assert response.json()["field_errors"]
