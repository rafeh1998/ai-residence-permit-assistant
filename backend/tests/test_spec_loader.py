"""Domain tests for the spec-backed runtime contract."""

from backend.spec import LEGACY_QUESTION_IDS, load_runtime_contract


def test_runtime_contract_is_loaded_from_spec():
    contract = load_runtime_contract()

    assert [question.id for question in contract.questions] == list(LEGACY_QUESTION_IDS)
    assert [question.type for question in contract.questions] == [
        "text",
        "text",
        "boolean",
        "boolean",
    ]
    assert all(question.required for question in contract.questions)


def test_runtime_contract_exposes_only_active_pdf_mappings():
    contract = load_runtime_contract()

    assert set(contract.field_map) == {
        "full_name",
        "city",
        "blocked_account_ok",
    }
    assert contract.field_map["full_name"]["field"] == "Antragsteller_Name"


def test_runtime_contract_exposes_filtered_presets():
    contract = load_runtime_contract()

    assert [preset.id for preset in contract.presets] == ["clean", "warning"]
    assert [preset.label for preset in contract.presets] == [
        "Clean Student",
        "Program Change Warning",
    ]
    for preset in contract.presets:
        assert set(preset.answers) == set(LEGACY_QUESTION_IDS)


def test_runtime_contract_version_is_stable():
    assert load_runtime_contract().version == load_runtime_contract().version
    assert len(load_runtime_contract().version) == 12
