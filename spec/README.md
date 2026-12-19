# Darmstadt Residence Permit — Domain & Data Spec

Spec sheet for the Darmstadt residence permit assistant. Data files only, no app code.

## Shared 4 JSON keys

These four keys form the only contract between questions, answers and the PDF field map:

| Key | Question | Type | PDF field (Darmstadt) |
| --- | --- | --- | --- |
| `full_name` | What is your full name? | text | `Antragsteller_Name` |
| `city` | Which city are you applying in? | text (default `Darmstadt`) | `Auslaenderbehoerde_Ort` |
| `study_change_flag` | Did you change your study program? | boolean | none (internal flag) |
| `blocked_account_ok` | Is your blocked account proof ready? | boolean | `Finanzierung_Vorhanden` |

## Files

- `questions.json` — ordered 4 questions (`id`, `text`, `type`, `required`, optional `default`).
- `field_map.json` — question id → Darmstadt PDF field name; `study_change_flag` maps to `null`.
- `warning_copy.md` — dummy warning text and rules.
- `test_clean.json` — fake answers, clean path (no warning).
- `test_warning.json` — fake answers, warning path.
- `tests/test_spec.py` — validation tests (pytest).

## Warning rule

Warning shows when `study_change_flag` is `true` **or** `blocked_account_ok` is `false`.
The warning does not stop the flow.

## Run validation

```
cd spec
python -m pytest -q
```

Requires `pytest` (see `requirements.txt`).

## Data policy

All sample data uses fake names only. No real PII.
