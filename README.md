# AI Residence Permit Assistant

End-to-end prototype for a Darmstadt residence permit extension assistant.

Scope: single city (Darmstadt), deterministic flow (no AI), PDF output, dummy confidence warning. The runtime asks the full real Darmstadt question set, with group sections, automatic visibility, and a grouped summary. It skips the two old demo questions (`full_name`, `city`) and keeps the two warning questions (`study_change_flag`, `blocked_account_ok`). The PDF still uses the temporary placeholder layout until the official Darmstadt PDF story.

## Repository layout

```
backend/      Pure domain modules: spec loading, validation, flow, review placeholder
frontend/     React + TypeScript + Vite app, typed API client, component tests, Playwright smoke
pdf_service/  PDF form filler (pypdf + reportlab) from answers JSON
spec/         Questions, PDF field map, warning copy, clean/warning fixtures
integration/  Single FastAPI app, typed API models, built-frontend serving
scripts/      OpenAPI export used to generate the frontend contract
```

## Shared data contract

Contract v2 is defined in `spec/questions.json` and `spec/field_maps/darmstadt.json`, and validated by `spec/tests/test_spec.py`. The legacy 4-question entries stay at the start of both spec files for compatibility. The runtime uses every contract-v2 question except the two demo questions (`full_name`, `city`); it keeps `study_change_flag` and `blocked_account_ok` because they drive the warning rules.

`spec/questions.json` starts with the 4 legacy questions and then holds the 86 ordered contract-v2 leaf questions, with groups for related and multi-field conditional sections. Repeated values use `text_list` and `record_list`, so the contract expands to every applicant-fillable field on pages 1-7 of the official Darmstadt form (179 PDF fields total): personal data, passport, family and children, previous addresses, purpose of stay, study/work, housing, financing, health insurance, legal declarations, requested validity, warning flags, and all document checklists/other-document lines. Each leaf question has:

- `id`: unique answer key, matching a key in `spec/field_maps/darmstadt.json`
- `text`: question prompt
- `type`: `text` | `date` | `boolean` | `choice` | `multichoice` | `text_list` | `record_list`
- `required`: boolean
- `choices` (for `choice` and `multichoice`): list of `{ "value", "label" }` objects
- `max_items` (for `text_list` and `record_list`): maximum number of entries
- `min_items` (optional, for `text_list`): minimum number of entries
- `item_fields` (for `record_list`): object of per-item fields, each using the same `text`, `date`, `boolean`, or `choice` schema
- `show_if` (optional on single questions): visibility condition; `{ "question": "<earlier id>", "equals": <value> }` or `{ "question": "<earlier id>", "in": [<values>] }`
- `section` (optional on single questions): title of the section shown above the question and used to group the summary

A question group holds related questions (optionally sharing one visibility condition):

- `id`: unique group id
- `title`: group title
- `show_if` (optional): visibility condition for conditional groups
- `questions`: ordered leaf questions

Group ids and leaf question ids share one unique id namespace. Groups do not appear in answers or the PDF field map.

`text_list` answers are arrays of strings. `record_list` answers are arrays of objects keyed by `item_fields`. Answers stay flat by leaf question id.

`show_if` controls whether a question or group applies. The referenced question must be an earlier unconditional leaf question. A missing trigger answer hides the node. `required` applies only while the question is visible. Hidden group answers are ignored and cleared before PDF filling; conditions live only in `questions.json`, not in the PDF field map.

`spec/field_maps/darmstadt.json` starts with the 4 legacy runtime keys mapped to placeholder PDF fields, then maps contract-v2 answer keys to real AcroForm fields in the official Darmstadt form (`integration/templates/darmstadt.pdf`):

- text/date: `{ "field": "<pdf field>", "kind": "text" }`
- boolean/choice: `{ "field": "<pdf field>", "kind": "radio", "states": { "<answer>": "<pdf on-state>" } }`
- single checkbox: `{ "field": "<pdf field>", "kind": "checkbox", "state": "<pdf on-state>" }`
- mutually exclusive choice checkboxes: `{ "kind": "choice_checkboxes", "state": "ja", "fields": { "<choice>": "<pdf checkbox field>" } }` (choices without a checkbox, such as `other`, may be omitted from `fields`)
- multichoice: `{ "kind": "multichoice", "state": "ja", "fields": { "<choice>": "<pdf checkbox field>" } }`
- text list: `{ "kind": "text_list", "max_items": 3, "index_base": 1, "pattern": "<pdf field with {i}>" }`
- record list: `{ "kind": "record_list", "max_items": 7, "index_base": 0, "item_fields": { "<name>": { "pattern": "<pdf field with {i}>", "kind": "text" } } }`
- internal-only answer: `null` (`study_change_flag`)

`{i}` is replaced with `index_base` through `index_base + max_items - 1` on expansion. Any `$` in a pattern is a literal character from the PDF field name.

PDF on-states are stored without the leading slash (`ja`, `nein`, `maennlich`, `weiblich`). The applicant name is split into `family_name` and `first_name`. All new optional fields default to `required: false`.

The contract intentionally excludes signature/date fields (`antragsteller.ort_datum`, `antragsteller.unterschrift`, `ort_datum`, `unterschrift`), the `GKZ` agency code, IntelliForm control buttons (`intelliform:*`), and every agency-only field on page 8. Tests verify that the mapped PDF fields equal the full applicant field set from pages 1-7, including button/radio state names.

Core fields (the full table is `spec/questions.json` plus `spec/field_maps/darmstadt.json`):

| Key | Type | PDF target | Warning trigger |
|-----|------|------------|-----------------|
| `family_name` | text | `antragsteller.familienname` | - |
| `first_name` | text | `antragsteller.vorname` | - |
| `birth_name` | text (optional) | `antragsteller.geburtsname` | - |
| `birth_date` | date | `antragsteller.geburtsdatum` | - |
| `birth_place` | text | `antragsteller.geburtsort` | - |
| `gender` | choice (`maennlich`, `weiblich`) | `antragsteller.geschlecht` | - |
| `marital_status` | choice (optional: `ledig`, `verheiratet`, `getrennt_lebend`, `geschieden`, `verwitwet`, `verpartnert`) | `antragsteller.familienstand` | - |
| `nationality` | text | `antragsteller.staatsangehoerigkeit_jetzige` | - |
| `passport_number` | text | `ausweispapier.seriennummer` | - |
| `passport_issuing_state` | text | `ausweispapier.ausstellender_staat` | - |
| `passport_issue_date` | date (optional) | `ausweispapier.ausstellungsdatum` | - |
| `passport_valid_until` | date | `ausweispapier.gueltigkeitsdauer` | - |
| `street_address` | text | `gegenwaertige_anschrift_strasse_hausnummer` | - |
| `postal_city` | text | `gegenwaertige_anschrift_plz_ort` | - |
| `email` | text | `kontakt_email` | - |
| `purpose_of_stay` | choice, default `study` (8 choices: 7 mutually exclusive checkboxes + `other`) | `zweck_aufenthalt_*` checkboxes | - |
| `purpose_other_text` | text (optional; visible when `purpose_of_stay` is `other`) | `zweck_aufenthalt_text` | - |
| `study_programs` | text_list (min 1, max 3; visible when `purpose_of_stay` is `study`) | `aufnahme_studium_fachrichtung1..3` | - |
| `universities` | text_list (min 1, max 5; visible when `purpose_of_stay` is `study`) | `name_anschrift_arbeitgebers_bezeichnung_ausbildungsstaette1..5` | - |
| `requested_permit_days` | text (optional) | `beantrage_aufenthaltserlaubnis_verlaengerung_tage` | - |
| `requested_permit_months` | text (optional) | `beantrage_aufenthaltserlaubnis_verlaengerung_monate` | - |
| `requested_permit_years` | text (optional) | `beantrage_aufenthaltserlaubnis_verlaengerung_jahre` | - |
| `blocked_account_ok` | boolean (legacy runtime: `Yes`/`No`) | `Finanzierung_Vorhanden` (placeholder) | `false` |
| `health_insurance_germany` | boolean (`true` -> `ja`, `false` -> `nein`) | `krankenversicherunsschutz_deutschland` | - |
| `health_insurers` | text_list (optional, max 3) | `krankenversicherunsschutz_deutschland_durch1..3` | - |
| `livelihood_source` | text (optional) | `lebensunterhalt_gesichert_durch` | - |
| `monthly_income` | text (optional) | `lebensunterhalt_gesichert_hoehe_einkuenfte` | - |
| `receives_benefits` | boolean (optional: `true` -> `ja`, `false` -> `nein`) | `sozialleistungen` | - |
| `study_change_flag` | boolean | `null` (internal flag) | `true` |
| `documents_ready` | multichoice (11 document checkboxes) | `vorzulegende_unterlagen_*` checkboxes | - |

Repeated groups:

| Key | Type | Bounds | PDF fields |
|-----|------|--------|------------|
| `study_programs` | text_list | min 1, max 3 | `aufnahme_studium_fachrichtung1..3` |
| `universities` | text_list | min 1, max 5 | `name_anschrift_arbeitgebers_bezeichnung_ausbildungsstaette1..5` |
| `health_insurers` | text_list | max 3 | `krankenversicherunsschutz_deutschland_durch1..3` |
| `benefit_types` | text_list | max 3 | `art_leistung1..3` |
| `joining_family_members` | text_list | max 2 | `familienangehoerige_nachkommen_wer1..2` |
| `criminal_record_details` | text_list | max 4 | `vorstrafen_grund_art_hoehe1..4` |
| `expulsion_or_entry_refusals` | text_list | max 9 | `ausweisung_einreise_verweigert1..9` |
| `criminal_investigations` | text_list | max 2 | `laufende_ermittlungsverfahren1..2` |
| `other_documents` | text_list | max 5 | `vorzulegende_unterlagen_text1..5` |
| `children` | record_list | max 7 | `kind.$0..$6.*` (family name, first name, birth date, gender, nationality, residence) |
| `previous_addresses` | record_list | max 3 | `fruehere.$1..$3.*` (city, from, to) |

Question groups (`show_if` is omitted on unconditional groups):

| Group | Trigger | Visible when | Questions |
|-------|---------|--------------|-----------|
| `passport_details` | — | always | all `passport_*` fields |
| `purpose_details` | — | always | `purpose_of_stay`, `purpose_other_text` |
| `study_details` | `purpose_of_stay` | `study` | `study_programs`, `universities` |
| `requested_permit_duration` | — | always | `requested_permit_days`, `requested_permit_months`, `requested_permit_years` |
| `livelihood_details` | `blocked_account_ok` | `true` | `livelihood_source`, `monthly_income` |
| `mother_details` | — | always | `mother_family_name`, `mother_first_name`, `mother_birth_name` |
| `father_details` | — | always | `father_family_name`, `father_first_name`, `father_birth_name` |
| `partner_details` | `marital_status` | `verheiratet`, `getrennt_lebend`, or `verpartnert` | all `partner_*` fields |
| `benefit_details` | `receives_benefits` | `true` | `benefit_types`, `benefits_recipient_name` |
| `intended_address_details` | — | always | `intended_address`, `intended_address_moved_on`, `intended_address_moved_from` |
| `german_language_details` | `german_language_skills` | `true` | `german_learned_through_1`, `german_learned_through_2` |
| `employment_details` | `purpose_of_stay` | `employment` | `intended_employment`, `vocational_training` |
| `criminal_record_section` | `criminal_record` | `true` | `criminal_record_location`, `criminal_record_details` |
| `housing_details` | — | always | `housing_type`, `housing_size_sqm` |

Single conditional questions:

| Question | Trigger | Visible when |
|----------|---------|--------------|
| `purpose_other_text` | `purpose_of_stay` | `other` |
| `health_insurers` | `health_insurance_germany` | `true` |
| `residence_since_date` | `residence_since_birth` | `false` |
| `joining_family_members` | `family_members_joining` | `true` |
| `previous_addresses` | `has_previous_addresses` | `true` |
| `housing_size_sqm` | `housing_type` | `dwelling` |

`confidence_warning` is `true` when `study_change_flag == true` OR `blocked_account_ok == false`. The warning never stops the flow.

## Shared architecture baseline

The baseline was introduced in merge order before the feature stories. Validation, full flow, official PDF, edit/resume, and review guidance extend these boundaries instead of creating new app patterns.

**Runtime layers**

- `backend/` contains pure domain code. It does not import FastAPI and does not read HTTP requests.
- `integration/api_models.py` is the Pydantic source of the request and response contract. `integration/api.py` maps HTTP actions to domain functions.
- `pdf_service/` fills or renders PDF bytes. It does not own session or UI state.
- `frontend/src/api/schema.d.ts` is generated from FastAPI's OpenAPI schema. Never edit it by hand.
- `frontend/src/features/flow`, `summary`, `review`, and `draft`, plus shared components, are the feature boundaries for the next stories.

**Typed stateless API**

- `GET /api/bootstrap` — contract version and sample shortcuts
- `POST /api/validate-answer` — validate one answer
- `POST /api/flow` — typed `open`, `back`, `edit`, `accept`, or `accept_edit` action; returns the next question or the summary plus cleaned accepted answers
- `POST /api/pdf` — validate and clean answers, then return the PDF directly

The server keeps no session or draft and writes no generated PDF file. Requests carry the accepted answers. Dates are stored and sent as ISO values; German display formatting is a later feature.

**Validation**

`backend/validation.py` owns every answer check. `POST /api/validate-answer` accepts all contract-v2 question ids. `POST /api/flow` checks only the answer just entered, and `POST /api/pdf` checks the complete answer set once before cleaning hidden answers and rendering. The same answer problem produces the same message in both places; messages include the question text. Validation covers required and optional text, real calendar dates in `YYYY-MM-DD`, booleans, offered single and multiple choices (no repeats), entry bounds for text and record lists, required record details, unexpected record details, missing answers for visible required questions, ignored answers for hidden questions, and unknown answer ids. The runtime flow skips questions that do not apply, drops stale answers for hidden questions, shows progress by visible question number without a fixed total, and builds a summary grouped by section. Summary values use choice labels, `Yes`/`No`, `None` for empty optional lists, and German `DD.MM.YYYY` dates. The placeholder PDF keeps only details that fit the temporary layout.

**Generated contract**

```bash
cd frontend
npm run generate:api
npm run check:api
```

`npm run check:api` regenerates the TypeScript contract and fails if the checked-in file differs. CI runs the same check, the frontend build and tests, all Python tests, and the Playwright smoke flow.

**Merge order**

Architecture baseline first, then validation, full flow, official PDF, edit/resume, and review guidance. Feature branches may start earlier against this contract, but they rebase before review and merge only when the story is complete.

## Spec files

- `questions.json` — legacy 4 questions first, then the ordered contract-v2 applicant questions: 41 top-level leaf questions plus 14 groups (7 unconditional groups covering 24 leaves and 7 conditional groups covering 21 leaves; 86 v2 leaf questions, 88 leaves total), with repeated `text_list` and `record_list` groups and `show_if` conditions. The legacy `study_change_flag` and `blocked_account_ok` entries replace the duplicate v2 leaves.
- `field_maps/darmstadt.json` — answer key to real Darmstadt PDF field mapping, including checkbox/radio on-states, plus the legacy runtime keys at the start (`full_name` -> `Antragsteller_Name`, `city` -> `Auslaenderbehoerde_Ort`, `blocked_account_ok` -> `Finanzierung_Vorhanden`; `study_change_flag` is `null`).
- `warning_copy.md` — dummy warning text and rules.
- `test_clean.json` — fake answers covering all visible questions (`purpose_of_stay="study"` hides `purpose_other_text` and `employment_details`); clean path (no warning).
- `test_warning.json` — fake answers covering all visible questions; warning path (`blocked_account_ok=false` hides `livelihood_source` and `monthly_income`).
- `tests/test_spec.py` — validation tests: contract schema, unique ids, real PDF field/state checks, fixture coverage, warning parity.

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

Install frontend dependencies once:

```bash
cd frontend
npm ci
```

Development uses two processes. Start the API, then the Vite dev server. Vite proxies `/api` to FastAPI, so no CORS setup is needed.

```bash
# terminal 1, repository root
python -m uvicorn integration.main:app --reload --port 8000

# terminal 2
cd frontend
npm run dev
```

Open the Vite URL (normally http://127.0.0.1:5173/).

For the production-style single-origin app, build the frontend first. FastAPI serves `frontend/dist` at the same address as the API:

```bash
cd frontend
npm run build
cd ..
python -m uvicorn integration.main:app --port 8000
```

Open http://127.0.0.1:8000/. `GET /health` returns `{"status":"ok"}`.

## Demo

The start screen loads sample shortcuts from the server:

- **Clean Student** — clean sample answers; no warning. Opens the grouped summary immediately.
- **Program Change Warning** — warning sample answers; the amber review banner shows and the grouped summary opens immediately.

`Reset session` (footer) and `Start over` (summary) clear the current answers and return to the start screen. The server keeps no session, draft, or generated PDF.

## Run the tests

The Python integration test expects `frontend/dist`, so build the frontend before running the whole Python suite.

```bash
cd frontend
npm ci
npm test                 # Vitest + React Testing Library
npm run build            # TypeScript check and Vite production build
npm run check:api        # generated OpenAPI types are current
npm run test:e2e         # builds, starts FastAPI, runs Playwright smoke
cd ..

pytest -q                # backend domain, PDF, spec, and API/integration tests
```

CI runs these checks on every pull request through `.github/workflows/ci.yml`.

## Runtime flow (temporary PDF layout)

The runtime uses the full contract-v2 question set except the demo questions `full_name` and `city`. The two warning questions `study_change_flag` and `blocked_account_ok` stay in the flow. Questions appear one per screen with their section title, progress shows the visible question number, and questions whose `show_if` condition is false are skipped. The summary is grouped by section and formats dates as `DD.MM.YYYY`.

The PDF still fills the temporary placeholder template (`Antragsteller_Name`, `Auslaenderbehoerde_Ort`, `Finanzierung_Vorhanden`) and only shows compatible details: the combined first and family name plus the blocked-account answer. The real Darmstadt PDF is the next story.

## Notes and limitations

- `integration/templates/darmstadt.pdf` is the official Darmstadt form used to validate the v2 field map; its dotted AcroForm names and German checkbox/radio on-states differ from the legacy placeholder fields (`Antragsteller_Name`, `Auslaenderbehoerde_Ort`, `Finanzierung_Vorhanden`) used at runtime.
- Runtime PDF filling uses the placeholder template at `integration/templates/placeholder.pdf`, created by `make_template` on first PDF request and gitignored. The PDF is returned directly; no generated file is kept.
- `pdf_service.fill_pdf` supports the legacy flat map and nested `{field, kind}` entries used at runtime; full filling of all contract-v2 kinds is follow-up work.
- The confidence warning is a dummy rule for the prototype, not a legal assessment.
- Browser draft saving, edit/back navigation, the official PDF, and real review guidance belong to later stories. The baseline server is stateless: the frontend sends accepted answers on every call. The guide has no back button yet.
