# Integrated Demo App

One FastAPI app that serves the frontend, the deterministic step engine and PDF generation, so the whole flow runs in a single browser tab.

## Run

From the repository root:

```bash
pip install -r integration/requirements.txt
uvicorn integration.main:app --reload
```

Open <http://127.0.0.1:8000/>. The integrated app expects the sibling folders `backend/`, `frontend/`, `pdf_service/` and `spec/` from this repository.

## Demo checklist

1. **Clean Student**: click the `Clean Student` preset. Answers are prefilled (Ada Lovelace, Darmstadt, no program change, blocked account ready). The summary shows **no** warning, and `Download PDF` returns a filled PDF.
2. **Program Change Warning**: click the `Program Change Warning` preset. Answers are prefilled (Grace Hopper, Darmstadt, program changed). The summary shows the confidence warning and the flow still completes with a filled PDF.

## Behavior notes

- Generated PDFs land in `integration/generated/` as `<session>_<n>.pdf` and are served at `/downloads/<filename>`.
- The placeholder template is created at `integration/templates/darmstadt.pdf` on first PDF request.
- `Reset session` (footer) and `Start over` (summary) clear the session and return to the start screen.
- API endpoints: `GET /health`, `POST /next-step`, `POST /generate-pdf`, `GET /downloads/{filename}`.

## Tests

```bash
cd integration && python -m pytest -q
```
