# Warning copy (dummy)

**Warning text:**

> Please review your answers. You reported a study program change or a missing
> blocked account proof. These may affect your residence permit application.
> You can still continue: this warning does not stop the flow.

## Rules

The warning is shown when **either** condition is true:

- `study_change_flag` is `true` (student changed study program), **or**
- `blocked_account_ok` is `false` (blocked account proof not ready).

The warning is informational only. It never blocks the user from continuing.

## Dummy answers

- `test_clean.json`: no warning (`study_change_flag=false`, `blocked_account_ok=true`).
- `test_warning.json`: warning (`study_change_flag=true` or `blocked_account_ok=false`).
