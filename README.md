# AI Residence Permit Assistant

End-to-end prototype for a Darmstadt residence permit extension assistant.

Scope: single city (Darmstadt), deterministic flow (no AI), PDF output, dummy confidence warning. A student answers four questions one at a time, sees a warning banner when their case needs advisor review, and downloads a filled PDF.

## Repository layout

```
backend/      FastAPI step engine: fixed 4-question order + dummy confidence warning
frontend/     Vanilla HTML/JS guided Q&A UI, warning banner, presets, session reset
pdf_service/  PDF form filler (pypdf + reportlab) from answers JSON
spec/         Questions, PDF field map, warning copy, clean/warning fixtures
integration/  Single FastAPI app wiring UI + step engine + PDF (the runnable app)
```

## Shared data contract

The whole flow uses these four JSON keys, the only contract between questions, answers and the PDF field map:

| Key | Meaning | PDF field | Warning trigger |
|-----|---------|-----------|-----------------|
| `full_name` | Student full name | `Antragsteller_Name` | - |
| `city` | Applying city (default `Darmstadt`) | `Auslaenderbehoerde_Ort` | - |
| `study_change_flag` | Changed study program? | `null` (internal flag) | `true` |
| `blocked_account_ok` | Blocked account proof ready? | `Finanzierung_Vorhanden` | `false` |

Question order is fixed: `full_name`, `city`, `study_change_flag`, `blocked_account_ok`.

`confidence_warning` is `true` when `study_change_flag == true` OR `blocked_account_ok == false`. The warning never stops the flow.

## Spec files

- `questions.json` — ordered 4 questions (`id`, `text`, `type`, `required`, optional `default`).
- `field_map.json` — question id to Darmstadt PDF field name; `study_change_flag` maps to `null`.
- `warning_copy.md` — dummy warning text and rules.
- `test_clean.json` — fake answers, clean path (no warning).
- `test_warning.json` — fake answers, warning path.
- `tests/test_spec.py` — validation tests (pytest).

All sample data uses fake names only. No real PII.

## Prerequisites

- Python 3.10+ (`python --version`)
- Node.js 18+ (only needed to run the frontend tests)
- Git

## Install from scratch

From the repository root (using a virtual environment is recommended so editors discover the interpreter):

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

In VS Code, run **Python: Select Interpreter** and choose the `.venv` interpreter (or your global Python). The repo does not hardcode an interpreter path; `pytest` is discovered through the selected interpreter.

The root `requirements.txt` pulls in everything the app and all module tests need (FastAPI, uvicorn, pypdf, reportlab, pytest, etc.).

Node dependencies for the frontend tests need no install step (built-in `node --test`).

## Run the app

From the repository root:

```bash
python -m uvicorn integration.main:app --reload --port 8000
```

Then open http://127.0.0.1:8000/ in a browser. The integrated app expects the sibling folders `backend/`, `frontend/`, `pdf_service/` and `spec/` from this repository.

- `GET /` — guided Q&A UI
- `GET /health` — `{"status":"ok"}`
- `POST /next-step` — next question or completion + warning flag
- `POST /generate-pdf` — generate a filled PDF, returns `download_url`
- `GET /downloads/<file>` — download a generated PDF

Generated PDFs are written to `integration/generated/` as `<session>_<n>.pdf` (gitignored) and served at `/downloads/<filename>`. The placeholder template is created at `integration/templates/darmstadt.pdf` on first PDF request.

## Demo

On the start screen use the presets:

- **Clean Student** — Ada Lovelace, Darmstadt, no program change, blocked account ready; no warning, flow completes normally with a filled PDF.
- **Program Change Warning** — Grace Hopper, Darmstadt, program changed (`study_change_flag = true`); amber warning banner shows and the flow continues with a filled PDF.

`Reset session` (footer) and `Start over` (summary) buttons clear all answers and return to the start screen. No student data is kept after the session.

## Run the tests

```bash
# Backend step engine
cd backend && python -m pytest -q && cd ..

# PDF form filler
cd pdf_service && python -m pytest -q && cd ..

# Domain spec validation
cd spec && python -m pytest -q && cd ..

# Integration (UI + engine + PDF)
cd integration && python -m pytest -q && cd ..

# Frontend mock API
cd frontend && node --test && cd ..
```

Expected: backend 11, pdf_service 6, spec 6, integration 10, frontend 6 — all passing.

## Notes and limitations

- The PDF template is a placeholder whose form fields (`Antragsteller_Name`, `Auslaenderbehoerde_Ort`, `Finanzierung_Vorhanden`) mirror the intended Darmstadt field map. It is not the official municipal PDF.
- The confidence warning is a dummy rule for the prototype, not a legal assessment.
- The step engine is stateless: the frontend sends the answers collected so far on every call.
