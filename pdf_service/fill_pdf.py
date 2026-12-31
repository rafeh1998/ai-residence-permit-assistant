"""Fill a Darmstadt-style residence permit PDF form from final student answers."""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
from typing import Any

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

# question id -> PDF AcroForm field name
FIELD_MAP: dict[str, str] = {
    "full_name": "Antragsteller_Name",
    "city": "Auslaenderbehoerde_Ort",
    "blocked_account_ok": "Finanzierung_Vorhanden",
    # study_change_flag is an internal flag, not a PDF field
}


def make_template(path: str) -> str:
    """Build a placeholder PDF with the AcroForm fields the real template has."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)

    pdf = canvas.Canvas(str(out))
    pdf.setFont("Helvetica", 12)
    pdf.drawString(72, 780, "Antrag auf Erteilung einer Aufenthaltserlaubnis")
    fields = [
        ("Antragsteller_Name", "Name"),
        ("Auslaenderbehoerde_Ort", "Auslanderbehorde (Ort)"),
        ("Finanzierung_Vorhanden", "Finanzierung vorhanden"),
    ]
    y = 720
    for name, label in fields:
        pdf.drawString(72, y + 20, label)
        pdf.acroForm.textfield(
            name=name,
            x=72,
            y=y,
            width=300,
            height=18,
            borderStyle="inset",
            forceBorder=True,
        )
        y -= 60
    pdf.showPage()
    pdf.save()
    return str(out)


def _serialize(value: Any) -> str:
    if isinstance(value, bool):
        return "Yes" if value else "No"
    return str(value)


def _resolve_values(
    answers: dict[str, Any],
    field_map: dict[str, Any],
) -> dict[str, str]:
    values: dict[str, str] = {}
    for key, target in field_map.items():
        if key not in answers or not target:
            continue
        if isinstance(target, dict):
            pdf_field = target.get("field")
            if not pdf_field:
                continue
            value = answers[key]
            states = target.get("states")
            if states:
                state_key = str(value).lower() if isinstance(value, bool) else str(value)
                value = states.get(state_key, value)
        else:
            pdf_field = target
            value = answers[key]
        values[pdf_field] = _serialize(value)
    return values


def render_pdf(
    answers: dict[str, Any],
    field_map: dict[str, Any],
    template_path: str,
) -> bytes:
    """Return a filled PDF as bytes without writing a server-side copy."""
    values = _resolve_values(answers, field_map)

    writer = PdfWriter(clone_from=PdfReader(template_path))
    # auto_regenerate builds appearance streams so filled values are visible in any viewer.
    for page in writer.pages:
        writer.update_page_form_field_values(page, values, auto_regenerate=True)

    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def fill_pdf(
    answers: dict[str, Any],
    field_map: dict[str, Any],
    template_path: str,
    out_path: str,
) -> str:
    """Write answers into the template's form fields and save to out_path."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(render_pdf(answers, field_map, template_path))
    return str(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fill the residence permit PDF form.")
    parser.add_argument("--answers", required=True, help="final answers JSON file")
    parser.add_argument("--out", required=True, help="output PDF path")
    parser.add_argument("--template", default=None, help="PDF template (default: generated placeholder)")
    args = parser.parse_args(argv)

    answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))

    template = args.template
    if template is None:
        template = str(Path(args.out).with_suffix(".template.pdf"))
        make_template(template)

    fill_pdf(answers, FIELD_MAP, template, args.out)
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
