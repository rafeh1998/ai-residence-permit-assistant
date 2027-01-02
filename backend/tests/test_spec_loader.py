"""Domain tests for the spec-backed runtime contract."""

from backend.spec import load_contract, load_runtime_contract


def test_runtime_contract_uses_the_real_questions_without_the_demo_questions():
    contract = load_runtime_contract()
    ids = [question.id for question in contract.questions]

    assert ids[:2] == ["study_change_flag", "blocked_account_ok"]
    assert "full_name" not in ids
    assert "city" not in ids
    assert len(ids) == len(load_contract().questions) - 2


def test_runtime_contract_exposes_active_pdf_mappings():
    contract = load_runtime_contract()

    assert "family_name" in contract.field_map
    assert contract.field_map["family_name"]["field"] == "antragsteller.familienname"
    assert "full_name" not in contract.field_map
    assert "city" not in contract.field_map
    assert "study_change_flag" not in contract.field_map


def test_runtime_contract_exposes_filtered_presets():
    contract = load_runtime_contract()

    assert [preset.id for preset in contract.presets] == ["clean", "warning"]
    assert [preset.label for preset in contract.presets] == [
        "Clean Student",
        "Program Change Warning",
    ]
    for preset in contract.presets:
        assert "full_name" not in preset.answers
        assert "city" not in preset.answers
        assert "family_name" in preset.answers
        assert "study_change_flag" in preset.answers
        assert "blocked_account_ok" in preset.answers


def test_runtime_contract_version_is_stable():
    assert load_runtime_contract().version == load_runtime_contract().version
    assert len(load_runtime_contract().version) == 12


def test_full_contract_loads_every_leaf_question_in_spec_order():
    contract = load_contract()

    assert len(contract.questions) == 88
    assert [question.id for question in contract.questions[:5]] == [
        "full_name",
        "city",
        "study_change_flag",
        "blocked_account_ok",
        "family_name",
    ]
    assert contract.questions[-1].id == "other_documents"


def test_questions_expose_the_section_title():
    contract = load_runtime_contract()

    assert contract.question("family_name").section == "Personal details"
    assert contract.question("passport_number").section == "Passport details"
    assert contract.question("study_programs").section == "Study details"
    assert contract.question("other_documents").section == "Declarations and documents"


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
