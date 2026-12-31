"""End-to-end tests for the single app serving the built React frontend."""

import io
from pathlib import Path

from fastapi.testclient import TestClient
from pypdf import PdfReader

from main import app

client = TestClient(app)

REPO_ROOT = Path(__file__).resolve().parents[2]
DIST_DIR = REPO_ROOT / "frontend" / "dist"
GENERATED_DIR = Path(__file__).resolve().parents[1] / "generated"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_built_frontend_index_is_served():
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Residence Permit Assistant" in response.text


def test_built_frontend_asset_is_served():
    assets = list((DIST_DIR / "assets").glob("*.js"))
    assert assets, "Run `npm run build` in frontend/ before pytest."

    response = client.get(f"/assets/{assets[0].name}")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


def test_old_application_routes_are_gone():
    assert client.post("/next-step", json={}).status_code in {404, 405}
    assert client.post("/generate-pdf", json={}).status_code in {404, 405}
    assert client.get("/downloads/example.pdf").status_code == 404


def test_complete_flow_returns_the_official_pdf_response():
    answers = {}
    for _ in range(10):
        response = client.post(
            "/api/flow",
            json={"answers": answers, "action": {"kind": "open"}},
        )
        body = response.json()
        screen = body["screen"]
        if screen["kind"] == "summary":
            break
        question = screen["question"]
        value = False if question["type"] == "boolean" else "Test Answer"
        answered = client.post(
            "/api/flow",
            json={
                "answers": answers,
                "action": {
                    "kind": "accept",
                    "question_id": question["id"],
                    "value": value,
                },
            },
        )
        answers = answered.json()["answers"]

    assert screen["kind"] == "summary"

    pdf = client.post("/api/pdf", json={"answers": answers})
    assert pdf.status_code == 200
    assert pdf.content.startswith(b"%PDF")
    fields = PdfReader(io.BytesIO(pdf.content)).get_fields() or {}
    assert fields["Antragsteller_Name"]["/V"] == "Test Answer"


def test_pdf_responses_do_not_create_server_files():
    assert not GENERATED_DIR.exists()
