import io
from pathlib import Path

import pytest
from pypdf import PdfReader

from pdf_service.fill_pdf import FIELD_MAP, fill_pdf, make_template, render_pdf

EXPECTED_FIELDS = [
    "Antragsteller_Name",
    "Auslaenderbehoerde_Ort",
    "Finanzierung_Vorhanden",
]


@pytest.fixture
def template(tmp_path):
    path = tmp_path / "template.pdf"
    make_template(str(path))
    return str(path)


def field_values(pdf_path):
    fields = PdfReader(pdf_path).get_fields() or {}
    return {name: (field.get("/V") if field else None) for name, field in fields.items()}


def test_make_template_has_expected_fields(template):
    assert set(field_values(template)) == set(EXPECTED_FIELDS)


def test_fill_populates_full_name(template, tmp_path):
    out = tmp_path / "out.pdf"
    fill_pdf(
        {"full_name": "Ayse Yilmaz"},
        FIELD_MAP,
        template,
        str(out),
    )
    assert field_values(str(out))["Antragsteller_Name"] == "Ayse Yilmaz"


def test_blocked_account_true_maps_to_yes(template, tmp_path):
    out = tmp_path / "out.pdf"
    fill_pdf({"blocked_account_ok": True}, FIELD_MAP, template, str(out))
    assert field_values(str(out))["Finanzierung_Vorhanden"] == "Yes"


def test_missing_answer_key_does_not_crash(template, tmp_path):
    out = tmp_path / "out.pdf"
    fill_pdf({"full_name": "Ayse Yilmaz"}, FIELD_MAP, template, str(out))
    values = field_values(str(out))
    assert values["Antragsteller_Name"] == "Ayse Yilmaz"
    assert values["Auslaenderbehoerde_Ort"] in (None, "")


def test_unknown_keys_are_ignored(template, tmp_path):
    out = tmp_path / "out.pdf"
    fill_pdf({"full_name": "Ayse Yilmaz", "foo": "bar"}, FIELD_MAP, template, str(out))
    assert "foo" not in field_values(str(out))


def test_nested_field_map_entries_keep_placeholder_output(template, tmp_path):
    out = tmp_path / "out.pdf"
    nested_map = {
        "full_name": {"field": "Antragsteller_Name", "kind": "text"},
        "blocked_account_ok": {"field": "Finanzierung_Vorhanden", "kind": "text"},
        "study_change_flag": None,
    }
    fill_pdf(
        {"full_name": "Ayse Yilmaz", "blocked_account_ok": True, "study_change_flag": True},
        nested_map,
        template,
        str(out),
    )
    values = field_values(str(out))
    assert values["Antragsteller_Name"] == "Ayse Yilmaz"
    assert values["Finanzierung_Vorhanden"] == "Yes"


def test_output_file_is_valid_pdf(template, tmp_path):
    out = tmp_path / "out.pdf"
    result = fill_pdf({"full_name": "Ayse Yilmaz"}, FIELD_MAP, template, str(out))
    assert result == str(out)
    assert Path(result).read_bytes().startswith(b"%PDF")


def test_render_pdf_returns_filled_pdf_bytes(template):
    data = render_pdf({"full_name": "Ayse Yilmaz"}, FIELD_MAP, template)
    assert data.startswith(b"%PDF")
    fields = PdfReader(io.BytesIO(data)).get_fields() or {}
    assert fields["Antragsteller_Name"]["/V"] == "Ayse Yilmaz"
