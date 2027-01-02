"""Domain tests for the spec-backed runtime contract."""

from backend.spec import LEGACY_QUESTION_IDS, load_contract, load_runtime_contract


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


def test_full_contract_loads_every_leaf_question_in_spec_order():
    contract = load_contract()

    assert len(contract.questions) == 88
    assert [question.id for question in contract.questions[:5]] == [
        *LEGACY_QUESTION_IDS,
        "family_name",
    ]
    assert contract.questions[-1].id == "other_documents"


def test_full_contract_parses_choices_bounds_items_and_group_visibility():
    contract = load_contract()

    gender = contract.question("gender")
    assert [choice["value"] for choice in gender.choices] == ["maennlich", "weiblich"]

    study_programs = contract.question("study_programs")
    assert study_programs.min_items == 1
    assert study_programs.max_items == 3
    assert study_programs.show_if == {"question": "purpose_of_stay", "equals": "study"}

    children = contract.question("children")
    assert children.max_items == 7
    assert set(children.item_fields) == {
        "family_name",
        "first_name",
        "birth_date",
        "gender",
        "nationality",
        "residence",
    }
    assert children.item_fields["birth_date"].type == "date"

    purpose_other = contract.question("purpose_other_text")
    assert purpose_other.show_if == {"question": "purpose_of_stay", "equals": "other"}
