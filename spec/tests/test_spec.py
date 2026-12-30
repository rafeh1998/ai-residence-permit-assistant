import json
from pathlib import Path

SPEC = Path(__file__).resolve().parent.parent

EXPECTED_QUESTIONS = [
    ("family_name", "text", True),
    ("first_name", "text", True),
    ("birth_name", "text", False),
    ("birth_date", "date", True),
    ("birth_place", "text", True),
    ("gender", "choice", True),
    ("marital_status", "choice", False),
    ("nationality", "text", True),
    ("passport_number", "text", True),
    ("passport_issuing_state", "text", True),
    ("passport_issue_date", "date", False),
    ("passport_valid_until", "date", True),
    ("passport_registered_with", "choice", False),
    ("passport_document_type", "text", False),
    ("passport_receipt_description_serial", "text", False),
    ("passport_received_with_permit", "boolean", False),
    ("street_address", "text", True),
    ("postal_city", "text", True),
    ("email", "text", True),
    ("purpose_of_stay", "choice", True),
    ("purpose_other_text", "text", False),
    ("study_programs", "text_list", True),
    ("universities", "text_list", True),
    ("requested_permit_days", "text", False),
    ("requested_permit_months", "text", False),
    ("requested_permit_years", "text", False),
    ("blocked_account_ok", "boolean", True),
    ("health_insurance_germany", "boolean", True),
    ("health_insurers", "text_list", False),
    ("livelihood_source", "text", False),
    ("monthly_income", "text", False),
    ("receives_benefits", "boolean", False),
    ("study_change_flag", "boolean", True),
    ("documents_ready", "multichoice", False),
    ("eye_color", "text", False),
    ("height_cm", "text", False),
    ("former_nationality", "text", False),
    ("residence_since_birth", "boolean", False),
    ("entered_with_visa", "boolean", False),
    ("entry_date", "date", False),
    ("residence_since_date", "date", False),
    ("existing_permit_authority", "text", False),
    ("existing_permit_issue_date", "date", False),
    ("mother_family_name", "text", False),
    ("mother_first_name", "text", False),
    ("mother_birth_name", "text", False),
    ("father_family_name", "text", False),
    ("father_first_name", "text", False),
    ("father_birth_name", "text", False),
    ("children", "record_list", False),
    ("partner_family_name", "text", False),
    ("partner_first_name", "text", False),
    ("partner_birth_name", "text", False),
    ("partner_birth_date", "date", False),
    ("partner_birth_place", "text", False),
    ("partner_nationality", "text", False),
    ("partner_former_nationality", "text", False),
    ("partner_last_residence_country", "text", False),
    ("partner_last_residence_kept", "boolean", False),
    ("benefit_types", "text_list", False),
    ("benefits_recipient_name", "text", False),
    ("family_members_joining", "boolean", False),
    ("joining_family_members", "text_list", False),
    ("has_previous_addresses", "boolean", False),
    ("previous_addresses", "record_list", False),
    ("return_authorization_valid_until", "date", False),
    ("return_authorization_country", "text", False),
    ("intended_address", "text", False),
    ("intended_address_moved_on", "date", False),
    ("intended_address_moved_from", "text", False),
    ("integration_efforts", "text", False),
    ("german_language_skills", "boolean", False),
    ("german_learned_through_1", "text", False),
    ("german_learned_through_2", "text", False),
    ("intended_employment", "text", False),
    ("vocational_training", "text", False),
    ("criminal_record", "boolean", False),
    ("criminal_record_location", "choice", False),
    ("criminal_record_details", "text_list", False),
    ("housing_type", "choice", False),
    ("housing_size_sqm", "text", False),
    ("expulsion_or_entry_refusals", "text_list", False),
    ("not_leader_of_organization", "boolean", False),
    ("not_member_of_organization", "boolean", False),
    ("criminal_investigations", "text_list", False),
    ("other_documents", "text_list", False),
]

ALLOWED_TYPES = {"text", "date", "boolean", "choice", "multichoice", "text_list", "record_list"}
LEGACY_QUESTION_IDS = ["full_name", "city", "study_change_flag", "blocked_account_ok"]
LEGACY_PDF_ONLY_IDS = {"full_name", "city", "blocked_account_ok"}

PARTNER_MARITAL_STATUSES = ["verheiratet", "getrennt_lebend", "verpartnert"]

EXPECTED_SHOW_IF = {
    "purpose_other_text": {"question": "purpose_of_stay", "equals": "other"},
    "health_insurers": {"question": "health_insurance_germany", "equals": True},
    "residence_since_date": {"question": "residence_since_birth", "equals": False},
    "joining_family_members": {"question": "family_members_joining", "equals": True},
    "previous_addresses": {"question": "has_previous_addresses", "equals": True},
    "housing_size_sqm": {"question": "housing_type", "equals": "dwelling"},
}

EXPECTED_GROUPS = {
    "passport_details": {
        "title": "Passport details",
        "questions": [
            "passport_number",
            "passport_issuing_state",
            "passport_issue_date",
            "passport_valid_until",
            "passport_registered_with",
            "passport_document_type",
            "passport_receipt_description_serial",
            "passport_received_with_permit",
        ],
    },
    "purpose_details": {
        "title": "Purpose of stay",
        "questions": ["purpose_of_stay", "purpose_other_text"],
    },
    "study_details": {
        "title": "Study details",
        "show_if": {"question": "purpose_of_stay", "equals": "study"},
        "questions": ["study_programs", "universities"],
    },
    "requested_permit_duration": {
        "title": "Requested permit duration",
        "questions": [
            "requested_permit_days",
            "requested_permit_months",
            "requested_permit_years",
        ],
    },
    "livelihood_details": {
        "title": "Livelihood details",
        "show_if": {"question": "blocked_account_ok", "equals": True},
        "questions": ["livelihood_source", "monthly_income"],
    },
    "mother_details": {
        "title": "Mother details",
        "questions": [
            "mother_family_name",
            "mother_first_name",
            "mother_birth_name",
        ],
    },
    "father_details": {
        "title": "Father details",
        "questions": [
            "father_family_name",
            "father_first_name",
            "father_birth_name",
        ],
    },
    "partner_details": {
        "title": "Partner details",
        "show_if": {"question": "marital_status", "in": PARTNER_MARITAL_STATUSES},
        "questions": [
            "partner_family_name",
            "partner_first_name",
            "partner_birth_name",
            "partner_birth_date",
            "partner_birth_place",
            "partner_nationality",
            "partner_former_nationality",
            "partner_last_residence_country",
            "partner_last_residence_kept",
        ],
    },
    "benefit_details": {
        "title": "Benefit details",
        "show_if": {"question": "receives_benefits", "equals": True},
        "questions": ["benefit_types", "benefits_recipient_name"],
    },
    "intended_address_details": {
        "title": "Intended address details",
        "questions": [
            "intended_address",
            "intended_address_moved_on",
            "intended_address_moved_from",
        ],
    },
    "german_language_details": {
        "title": "German language details",
        "show_if": {"question": "german_language_skills", "equals": True},
        "questions": ["german_learned_through_1", "german_learned_through_2"],
    },
    "employment_details": {
        "title": "Employment details",
        "show_if": {"question": "purpose_of_stay", "equals": "employment"},
        "questions": ["intended_employment", "vocational_training"],
    },
    "criminal_record_section": {
        "title": "Criminal record details",
        "show_if": {"question": "criminal_record", "equals": True},
        "questions": [
            "criminal_record_location",
            "criminal_record_details",
        ],
    },
    "housing_details": {
        "title": "Housing details",
        "questions": ["housing_type", "housing_size_sqm"],
    },
}


def load(name):
    with (SPEC / name).open(encoding="utf-8") as f:
        return json.load(f)


def iter_questions(nodes):
    for node in nodes:
        if "questions" in node:
            yield from node["questions"]
        else:
            yield node


def all_questions(nodes=None):
    if nodes is None:
        nodes = load("questions.json")
    return {q["id"]: q for q in iter_questions(nodes)}


def iter_ids(nodes):
    for node in nodes:
        yield node["id"]
        if "questions" in node:
            yield from iter_ids(node["questions"])


def is_visible(question, answers):
    condition = question.get("show_if")
    if condition is None:
        return True
    trigger = condition["question"]
    if trigger not in answers:
        return False
    answer = answers[trigger]
    if "equals" in condition:
        return answer == condition["equals"]
    return answer in condition["in"]


def visible_question_ids(nodes, answers):
    visible = set()
    for node in nodes:
        if not is_visible(node, answers):
            continue
        if "questions" in node:
            visible.update(q["id"] for q in node["questions"] if is_visible(q, answers))
        else:
            visible.add(node["id"])
    return visible


def test_questions_match_student_contract_in_order():
    nodes = load("questions.json")
    assert [node["id"] for node in nodes[:4]] == LEGACY_QUESTION_IDS
    actual = [(q["id"], q.get("type"), q.get("required")) for q in iter_questions(nodes)]
    actual_rest = [entry for entry in actual if entry[0] not in LEGACY_QUESTION_IDS]
    expected_rest = [entry for entry in EXPECTED_QUESTIONS if entry[0] not in LEGACY_QUESTION_IDS]
    assert actual_rest == expected_rest


def test_question_groups_match_contract():
    groups = [node for node in load("questions.json") if "questions" in node]

    def summary(group):
        entry = {
            "title": group.get("title"),
            "questions": [q["id"] for q in group["questions"]],
        }
        if "show_if" in group:
            entry["show_if"] = group["show_if"]
        return entry

    actual = {group["id"]: summary(group) for group in groups}
    assert actual == EXPECTED_GROUPS
    assert [group["id"] for group in groups] == list(EXPECTED_GROUPS)


def test_group_shape_and_placement():
    nodes = load("questions.json")
    for node in nodes:
        if "questions" not in node:
            continue
        assert set(node) in (
            {"id", "title", "questions"},
            {"id", "title", "show_if", "questions"},
        ), node.get("id")
        assert isinstance(node["title"], str) and node["title"].strip(), node["id"]
        assert isinstance(node["questions"], list) and node["questions"], node["id"]
        if "show_if" in node:
            for child in node["questions"]:
                assert "show_if" not in child, child["id"]
    flat = [q["id"] for q in iter_questions(nodes)]
    assert flat.index("benefit_types") + 1 == flat.index("benefits_recipient_name")


def test_questions_declare_expected_visibility_rules():
    questions = iter_questions(load("questions.json"))
    actual = {q["id"]: q["show_if"] for q in questions if "show_if" in q}
    assert actual == EXPECTED_SHOW_IF


def test_show_if_rules_reference_earlier_questions_with_valid_values():
    questions = load("questions.json")
    by_id = all_questions(questions)
    seen = set()

    def check_condition(node):
        condition = node.get("show_if")
        if condition is None:
            return
        assert isinstance(condition, dict), node["id"]
        assert set(condition) in (
            {"question", "equals"},
            {"question", "in"},
        ), node["id"]
        trigger_id = condition["question"]
        assert trigger_id in seen, (node["id"], trigger_id)
        trigger = by_id[trigger_id]
        if trigger["type"] == "boolean":
            allowed = [True, False]
        elif trigger["type"] == "choice":
            allowed = [choice["value"] for choice in trigger["choices"]]
        else:
            raise AssertionError((node["id"], trigger_id, trigger["type"]))
        if "equals" in condition:
            assert condition["equals"] in allowed, node["id"]
        else:
            values = condition["in"]
            assert isinstance(values, list) and values, node["id"]
            assert all(value in allowed for value in values), node["id"]

    for node in questions:
        check_condition(node)
        if "questions" in node:
            for child in node["questions"]:
                check_condition(child)
                seen.add(child["id"])
        else:
            seen.add(node["id"])


def test_show_if_hides_dependent_questions_until_trigger_matches():
    nodes = load("questions.json")
    by_id = {node["id"]: node for node in nodes}
    by_id.update(all_questions(nodes))
    assert not is_visible(by_id["benefit_details"], {})
    assert not is_visible(by_id["benefit_details"], {"receives_benefits": False})
    assert is_visible(by_id["benefit_details"], {"receives_benefits": True})
    assert not is_visible(
        by_id["residence_since_date"], {"residence_since_birth": True}
    )
    assert is_visible(by_id["residence_since_date"], {"residence_since_birth": False})
    assert not is_visible(by_id["partner_details"], {"marital_status": "ledig"})
    for status in PARTNER_MARITAL_STATUSES:
        assert is_visible(by_id["partner_details"], {"marital_status": status})
    assert not is_visible(by_id["study_details"], {"purpose_of_stay": "employment"})
    assert is_visible(by_id["study_details"], {"purpose_of_stay": "study"})
    assert not is_visible(by_id["employment_details"], {"purpose_of_stay": "study"})
    assert is_visible(by_id["employment_details"], {"purpose_of_stay": "employment"})
    assert not is_visible(by_id["purpose_other_text"], {"purpose_of_stay": "study"})
    assert is_visible(by_id["purpose_other_text"], {"purpose_of_stay": "other"})


def test_question_ids_are_unique():
    ids = list(iter_ids(load("questions.json")))
    assert len(ids) == len(set(ids))


def test_questions_have_text_and_allowed_type():
    for q in iter_questions(load("questions.json")):
        assert isinstance(q["text"], str) and q["text"].strip()
        assert q["type"] in ALLOWED_TYPES
        assert isinstance(q["required"], bool)


def test_legacy_and_new_name_questions_present():
    ids = set(all_questions())
    assert {"full_name", "city"} <= ids
    assert {"family_name", "first_name"} <= ids


def test_choice_questions_declare_choices():
    for q in iter_questions(load("questions.json")):
        if q["type"] in {"choice", "multichoice"}:
            assert isinstance(q.get("choices"), list) and q["choices"]
            for choice in q["choices"]:
                assert isinstance(choice.get("value"), str) and choice["value"].strip()
                assert isinstance(choice.get("label"), str) and choice["label"].strip()


def test_gender_choices_match_form():
    questions = all_questions()
    assert "gender" in questions
    assert [c["value"] for c in questions["gender"].get("choices", [])] == ["maennlich", "weiblich"]


def test_marital_status_choices_match_form():
    questions = all_questions()
    assert "marital_status" in questions
    assert [c["value"] for c in questions["marital_status"].get("choices", [])] == [
        "ledig",
        "verheiratet",
        "getrennt_lebend",
        "geschieden",
        "verwitwet",
        "verpartnert",
    ]


def test_purpose_of_stay_defaults_to_study():
    questions = all_questions()
    assert "purpose_of_stay" in questions
    assert questions["purpose_of_stay"].get("default") == "study"


EXPECTED_PDF_FIELDS = {
    "family_name": "antragsteller.familienname",
    "first_name": "antragsteller.vorname",
    "birth_name": "antragsteller.geburtsname",
    "birth_date": "antragsteller.geburtsdatum",
    "birth_place": "antragsteller.geburtsort",
    "gender": "antragsteller.geschlecht",
    "marital_status": "antragsteller.familienstand",
    "nationality": "antragsteller.staatsangehoerigkeit_jetzige",
    "passport_number": "ausweispapier.seriennummer",
    "passport_issuing_state": "ausweispapier.ausstellender_staat",
    "passport_issue_date": "ausweispapier.ausstellungsdatum",
    "passport_valid_until": "ausweispapier.gueltigkeitsdauer",
    "street_address": "gegenwaertige_anschrift_strasse_hausnummer",
    "postal_city": "gegenwaertige_anschrift_plz_ort",
    "email": "kontakt_email",
    "purpose_of_stay": "zweck_aufenthalt_*",
    "purpose_other_text": "zweck_aufenthalt_text",
    "requested_permit_days": "beantrage_aufenthaltserlaubnis_verlaengerung_tage",
    "requested_permit_months": "beantrage_aufenthaltserlaubnis_verlaengerung_monate",
    "requested_permit_years": "beantrage_aufenthaltserlaubnis_verlaengerung_jahre",
    "health_insurance_germany": "krankenversicherunsschutz_deutschland",
    "livelihood_source": "lebensunterhalt_gesichert_durch",
    "monthly_income": "lebensunterhalt_gesichert_hoehe_einkuenfte",
    "receives_benefits": "sozialleistungen",
    "study_change_flag": None,
    "documents_ready": "vorzulegende_unterlagen_*",
    "eye_color": "antragsteller.augenfarbe",
    "height_cm": "antragsteller.groesse",
    "former_nationality": "antragsteller.staatsangehoerigkeit_fruehere",
    "residence_since_birth": "aufenthalt_seit_geburt",
    "entered_with_visa": "einreise__visum_auslandsvertretung",
    "entry_date": "einreise_datum_wann",
    "residence_since_date": "seit_datum",
    "existing_permit_authority": "vorhandene_aufenthaltserlaubnis_ausstellende_behoerde",
    "existing_permit_issue_date": "vorhandene_aufenthaltserlaubnis_ausstellungsdatum",
    "mother_family_name": "familienname_mutter_seite2",
    "mother_first_name": "vorname_mutter_seite2",
    "mother_birth_name": "geburtsname_mutter_seite2",
    "father_family_name": "familienname_vater_seite2",
    "father_first_name": "vorname_vater_seite2",
    "father_birth_name": "geburtsname_vater_seite2",
    "partner_family_name": "partner.familienname",
    "partner_first_name": "partner.vorname",
    "partner_birth_name": "partner.geburtsname",
    "partner_birth_date": "partner.geburtsdatum",
    "partner_birth_place": "partner.geburtsort",
    "partner_nationality": "partner.staatsangehoerigkeit_jetzige",
    "partner_former_nationality": "partner.staatsangehoerigkeit_fruehere",
    "partner_last_residence_country": "partner.letzter_wohnort_herkunftsland",
    "partner_last_residence_kept": "partner.letzter_wohnort_beibehalten",
    "passport_registered_with": "ausweispapier.eingetragen",
    "passport_document_type": "ausweispapier.genaue_bezeichnung",
    "family_members_joining": "familienangehoerige_nachkommen",
    "has_previous_addresses": "fruehere_anschriften",
    "return_authorization_valid_until": "rueckkehrberechtigung.gueltig_bis",
    "return_authorization_country": "rueckkehrberechtigung.nach",
    "benefits_recipient_name": "sozialleistungen_name",
    "intended_address": "vorgesehener_aufenthaltsort.anschrift",
    "intended_address_moved_on": "vorgesehener_aufenthaltsort.zugezogen_am",
    "intended_address_moved_from": "vorgesehener_aufenthaltsort.zugezogen_von",
    "integration_efforts": "beabsichtigte_eingliederungsbestrebungen",
    "german_language_skills": "deutsche_sprachkenntnisse",
    "german_learned_through_1": "deutsche_sprachkenntnisse_erworben_durch1",
    "german_learned_through_2": "deutsche_sprachkenntnisse_erworben_durch2",
    "intended_employment": "erwerbstaetigkeit_beabsichtigte",
    "vocational_training": "erwerbstaetigkeit_berufsausbildung",
    "criminal_record": "vorstrafen",
    "criminal_record_location": "vorstrafen_*",
    "housing_type": "wohnungsunterbringung_*",
    "housing_size_sqm": "wohnungsunterbringung_mit_groesse",
    "not_leader_of_organization": "erklaere_niemals_leiter",
    "not_member_of_organization": "erklaere_niemals_vereinigung",
    "passport_receipt_description_serial": "empfangsbestaetigung_bezeichnung_seriennummer",
    "passport_received_with_permit": "mit_aufenthaltserlaubnis",
}

EXPECTED_REPEATED_FIELDS = {
  "study_programs": {
    "kind": "text_list",
    "max_items": 3,
    "index_base": 1,
    "pattern": "aufnahme_studium_fachrichtung{i}"
  },
  "universities": {
    "kind": "text_list",
    "max_items": 5,
    "index_base": 1,
    "pattern": "name_anschrift_arbeitgebers_bezeichnung_ausbildungsstaette{i}"
  },
  "health_insurers": {
    "kind": "text_list",
    "max_items": 3,
    "index_base": 1,
    "pattern": "krankenversicherunsschutz_deutschland_durch{i}"
  },
  "benefit_types": {
    "kind": "text_list",
    "max_items": 3,
    "index_base": 1,
    "pattern": "art_leistung{i}"
  },
  "joining_family_members": {
    "kind": "text_list",
    "max_items": 2,
    "index_base": 1,
    "pattern": "familienangehoerige_nachkommen_wer{i}"
  },
  "criminal_record_details": {
    "kind": "text_list",
    "max_items": 4,
    "index_base": 1,
    "pattern": "vorstrafen_grund_art_hoehe{i}"
  },
  "expulsion_or_entry_refusals": {
    "kind": "text_list",
    "max_items": 9,
    "index_base": 1,
    "pattern": "ausweisung_einreise_verweigert{i}"
  },
  "criminal_investigations": {
    "kind": "text_list",
    "max_items": 2,
    "index_base": 1,
    "pattern": "laufende_ermittlungsverfahren{i}"
  },
  "other_documents": {
    "kind": "text_list",
    "max_items": 5,
    "index_base": 1,
    "pattern": "vorzulegende_unterlagen_text{i}"
  },
  "children": {
    "kind": "record_list",
    "max_items": 7,
    "index_base": 0,
    "item_fields": {
      "family_name": {
        "pattern": "kind.${i}.familienname",
        "kind": "text"
      },
      "first_name": {
        "pattern": "kind.${i}.vorname",
        "kind": "text"
      },
      "birth_date": {
        "pattern": "kind.${i}.geburtsdatum",
        "kind": "text"
      },
      "gender": {
        "pattern": "kind.${i}.geschlecht",
        "kind": "radio",
        "states": {
          "maennlich": "maennlich",
          "weiblich": "weiblich"
        }
      },
      "nationality": {
        "pattern": "kind.${i}.staatsangehoerigkeit",
        "kind": "text"
      },
      "residence": {
        "pattern": "kind.${i}.wohnort",
        "kind": "text"
      }
    }
  },
  "previous_addresses": {
    "kind": "record_list",
    "max_items": 3,
    "index_base": 1,
    "item_fields": {
      "city": {
        "pattern": "fruehere.${i}.anschriften_in",
        "kind": "text"
      },
      "from": {
        "pattern": "fruehere.${i}.anschriften_von",
        "kind": "text"
      },
      "to": {
        "pattern": "fruehere.${i}.anschriften_bis",
        "kind": "text"
      }
    }
  }
}

EXPECTED_MIN_ITEMS = {
  "study_programs": 1,
  "universities": 1
}

DOCUMENT_FIELDS = {
    "passport": "vorzulegende_unterlagen_ausweispapier",
    "enrolment_certificate": "vorzulegende_unterlagen_immatrikulationsbescheinigung",
    "health_insurance_proof": "vorzulegende_unterlagen_krankenversicherungsnachweis",
    "rental_contract": "vorzulegende_unterlagen_mietvertrag",
    "income_proof": "vorzulegende_unterlagen_einkommensnachweis",
    "maintenance_proof": "vorzulegende_unterlagen_nachweis_unterhaltsleistungen",
    "guarantee_declaration": "vorzulegende_unterlagen_verpflichtungserklaerung_Buergschaft",
    "employment_contract": "vorzulegende_unterlagen_arbeitsvertrag",
    "medical_examination": "vorzulegende_unterlagen_aerztliche_untersuchung",
    "school_certificate": "vorzulegende_unterlagen_schulbescheinigung",
    "certificate_of_conduct": "vorzulegende_unterlagen_fuehrungszeugnis",
}

PURPOSE_FIELDS = {
    "study": "zweck_aufenthalt_ausbildung",
    "former_german": "zweck_aufenthalt_ehem_deutscher",
    "employment": "zweck_aufenthalt_erwerbstaetigkeit",
    "family": "zweck_aufenthalt_familiaere_gruende",
    "international_law": "zweck_aufenthalt_gemaess",
    "political": "zweck_aufenthalt_politische_gruende",
    "return": "zweck_aufenthalt_wiederkehr",
}

CRIMINAL_RECORD_LOCATION_FIELDS = {
    "abroad": "vorstrafen_ausland",
    "germany": "vorstrafen_deutschland",
}

HOUSING_FIELDS = {
    "dwelling": "wohnungsunterbringung_mit",
    "shared_accommodation": "wohnungsunterbringung_sammelunterkunft",
}

CHECKBOX_CHOICE_FIELDS = {
    "purpose_of_stay": PURPOSE_FIELDS,
    "criminal_record_location": CRIMINAL_RECORD_LOCATION_FIELDS,
    "housing_type": HOUSING_FIELDS,
}

TEMPLATE = SPEC.parent / "integration" / "templates" / "darmstadt.pdf"
PLACEHOLDER_FIELDS = {
    "Antragsteller_Name",
    "Auslaenderbehoerde_Ort",
    "Finanzierung_Vorhanden",
}


def template_fields():
    from pypdf import PdfReader

    return PdfReader(str(TEMPLATE)).get_fields() or {}


def button_states(field):
    states = set()

    def collect(widget):
        if hasattr(widget, "get_object"):
            widget = widget.get_object()
        recorded = widget.get("/_States_")
        if recorded:
            for state in recorded:
                if str(state) != "/Off":
                    states.add(str(state).lstrip("/"))
        appearance = widget.get("/AP")
        if appearance is not None and hasattr(appearance, "get_object"):
            appearance = appearance.get_object()
        if appearance:
            normal = appearance.get("/N")
            if normal is not None and hasattr(normal, "get_object"):
                normal = normal.get_object()
            if hasattr(normal, "keys"):
                for state in normal.keys():
                    if str(state) != "/Off":
                        states.add(str(state).lstrip("/"))
        kids = widget.get("/Kids")
        if kids:
            for kid in kids:
                collect(kid)

    collect(field)
    return states


EXCLUDED_PDF_FIELDS = {
    "GKZ",
    "antragsteller.ort_datum",
    "antragsteller.unterschrift",
    "ort_datum",
    "unterschrift",
}


def applicant_pdf_fields():
    from pypdf import PdfReader

    reader = PdfReader(str(TEMPLATE))
    names = set()
    for page in reader.pages[:7]:
        annots = page.get("/Annots")
        annots = annots.get_object() if annots is not None else []
        for annot in annots:
            obj = annot.get_object()
            parts = []
            node = obj
            guard = 0
            while node is not None and guard < 12:
                title = node.get("/T")
                if title:
                    parts.append(str(title))
                parent = node.get("/Parent")
                node = parent.get_object() if parent is not None else None
                guard += 1
            name = ".".join(reversed(parts))
            if name and not name.startswith("intelliform:") and name not in EXCLUDED_PDF_FIELDS:
                names.add(name)
    return names


def expand_pattern(pattern, index_base, max_items):
    return [
        pattern.replace("{i}", str(index_base + offset))
        for offset in range(max_items)
    ]


def mapped_pdf_fields(field_map):
    mapped = set()
    for entry in field_map.values():
        if not isinstance(entry, dict):
            continue
        if "field" in entry:
            mapped.add(entry["field"])
        if "fields" in entry:
            mapped.update(entry["fields"].values())
        if entry.get("kind") == "text_list":
            mapped.update(
                expand_pattern(entry["pattern"], entry["index_base"], entry["max_items"])
            )
        if entry.get("kind") == "record_list":
            for item in entry["item_fields"].values():
                mapped.update(
                    expand_pattern(item["pattern"], entry["index_base"], entry["max_items"])
                )
    return mapped


def test_field_map_covers_all_applicant_pdf_fields():
    field_map = load("field_maps/darmstadt.json")
    contract_map = {k: v for k, v in field_map.items() if k not in LEGACY_PDF_ONLY_IDS}
    assert mapped_pdf_fields(contract_map) == applicant_pdf_fields() - {"lebensunterhalt_gesichert"}


def test_documents_ready_includes_all_document_checkboxes():
    fields = applicant_pdf_fields()
    expected = {
        field
        for field in fields
        if field.startswith("vorzulegende_unterlagen_")
        and not field.startswith("vorzulegende_unterlagen_text")
    }
    entry = load("field_maps/darmstadt.json")["documents_ready"]
    assert set(entry["fields"].values()) == expected


def assert_leaf_mapping(label, target, leaf, qtype, choices, fields):
    assert target in fields, label
    kind = leaf["kind"]
    if kind == "text":
        assert fields[target].get("/FT") == "/Tx", label
        assert qtype in {"text", "date"}, label
    elif kind == "checkbox":
        assert qtype == "boolean", label
        assert leaf["state"] in button_states(fields[target]), label
    elif kind == "radio":
        assert qtype in {"boolean", "choice"}, label
        states = button_states(fields[target])
        assert set(leaf["states"].values()) <= states, label
        if qtype == "boolean":
            assert set(leaf["states"]) == {"true", "false"}, label
        else:
            assert set(leaf["states"]) == choices, label
    else:
        raise AssertionError((label, kind))


def test_question_lists_declare_bounds_and_item_schema():
    questions = all_questions()
    repeated_ids = set(EXPECTED_REPEATED_FIELDS)
    list_questions = [q for q in questions.values() if q["type"] in {"text_list", "record_list"}]
    assert {q["id"] for q in list_questions} == repeated_ids
    for question in list_questions:
        assert isinstance(question.get("max_items"), int) and question["max_items"] > 0
        min_items = question.get("min_items", 0)
        assert isinstance(min_items, int)
        assert 0 <= min_items <= question["max_items"]
        if question["type"] == "record_list":
            assert isinstance(question.get("item_fields"), dict) and question["item_fields"]
            for field_id, field in question["item_fields"].items():
                assert isinstance(field_id, str) and field_id
                assert isinstance(field.get("text"), str) and field["text"].strip()
                assert field["type"] in {"text", "date", "boolean", "choice"}
                assert isinstance(field["required"], bool)
                if field["type"] == "choice":
                    choices = field.get("choices")
                    assert isinstance(choices, list) and choices
                    for choice in choices:
                        assert isinstance(choice.get("value"), str) and choice["value"].strip()
                        assert isinstance(choice.get("label"), str) and choice["label"].strip()


def test_repeated_field_map_matches_expected_definitions():
    field_map = load("field_maps/darmstadt.json")
    questions = all_questions()
    for question_id, expected in EXPECTED_REPEATED_FIELDS.items():
        assert question_id in field_map, question_id
        assert question_id in questions, question_id
        assert field_map[question_id] == expected, question_id
        question = questions[question_id]
        assert question["type"] == expected["kind"], question_id
        assert question["max_items"] == expected["max_items"], question_id
        assert question.get("min_items", 0) == EXPECTED_MIN_ITEMS.get(question_id, 0), question_id


def test_field_map_kinds_match_pdf_field_types_and_states():
    fields = template_fields()
    field_map = load("field_maps/darmstadt.json")
    questions = all_questions()
    for question_id, entry in field_map.items():
        if entry is None or question_id in LEGACY_PDF_ONLY_IDS:
            continue
        assert isinstance(entry, dict), question_id
        kind = entry.get("kind")
        question = questions[question_id]
        if question["type"] == "text_list":
            assert kind == "text_list", question_id
            for target in expand_pattern(
                entry["pattern"], entry["index_base"], entry["max_items"]
            ):
                assert fields[target].get("/FT") == "/Tx", (question_id, target)
        elif question["type"] == "record_list":
            assert kind == "record_list", question_id
            assert set(entry["item_fields"]) == set(question["item_fields"]), question_id
            for field_id, item_entry in entry["item_fields"].items():
                item_question = question["item_fields"][field_id]
                choices = {
                    choice["value"] for choice in item_question.get("choices", [])
                }
                for target in expand_pattern(
                    item_entry["pattern"], entry["index_base"], entry["max_items"]
                ):
                    assert_leaf_mapping(
                        (question_id, field_id, target),
                        target,
                        item_entry,
                        item_question["type"],
                        choices,
                        fields,
                    )
        else:
            if kind in {"multichoice", "choice_checkboxes"}:
                expected_type = "multichoice" if kind == "multichoice" else "choice"
                assert question["type"] == expected_type, question_id
                choices = {choice["value"] for choice in question["choices"]}
                if kind == "multichoice":
                    assert set(entry["fields"]) == choices, question_id
                else:
                    assert set(entry["fields"]) <= choices, question_id
                for target in entry["fields"].values():
                    assert entry["state"] in button_states(fields[target]), question_id
            else:
                choices = {choice["value"] for choice in question.get("choices", [])}
                assert_leaf_mapping(
                    question_id,
                    entry["field"],
                    entry,
                    question["type"],
                    choices,
                    fields,
                )


def assert_answer_value(question, value, context):
    kind = question["type"]
    if kind in {"text", "date"}:
        assert isinstance(value, str) and value.strip(), context
    elif kind == "boolean":
        assert isinstance(value, bool), context
    elif kind == "choice":
        choices = {c["value"] for c in question["choices"]}
        assert value in choices, context
    elif kind == "multichoice":
        choices = {c["value"] for c in question["choices"]}
        assert isinstance(value, list), context
        assert set(value) <= choices, context
    elif kind == "text_list":
        assert isinstance(value, list), context
        min_items = question.get("min_items", 0)
        assert min_items <= len(value) <= question["max_items"], context
        assert all(isinstance(item, str) and item.strip() for item in value), context
    elif kind == "record_list":
        assert isinstance(value, list), context
        assert len(value) <= question["max_items"], context
        for index, item in enumerate(value):
            assert isinstance(item, dict), (context, index)
            assert set(item) == set(question["item_fields"]), (context, index)
            for field_id, field in question["item_fields"].items():
                assert_answer_value(field, item[field_id], (context, index, field_id))
    else:
        raise AssertionError((context, kind))


def test_field_map_keys_match_question_ids():
    question_ids = set(all_questions())
    assert set(load("field_maps/darmstadt.json")) == question_ids


def test_legacy_field_map_entries_are_preserved_at_start():
    darmstadt = load("field_maps/darmstadt.json")
    field_order = ["full_name", "city", "blocked_account_ok", "study_change_flag"]
    assert list(darmstadt)[:4] == field_order
    assert darmstadt["full_name"] == {"field": "Antragsteller_Name", "kind": "text"}
    assert darmstadt["city"] == {"field": "Auslaenderbehoerde_Ort", "kind": "text"}
    assert darmstadt["blocked_account_ok"] == {
        "field": "Finanzierung_Vorhanden",
        "kind": "text",
    }
    assert darmstadt["study_change_flag"] is None


def test_real_template_is_used():
    assert TEMPLATE.is_file()
    fields = template_fields()
    assert "antragsteller.familienname" in fields
    assert not (PLACEHOLDER_FIELDS & set(fields))


def test_field_map_targets_real_template_fields():
    fields = template_fields()
    field_map = load("field_maps/darmstadt.json")
    for question_id, expected_field in EXPECTED_PDF_FIELDS.items():
        assert question_id in field_map, question_id
        entry = field_map[question_id]
        if expected_field is None:
            assert entry is None
            continue
        if question_id == "documents_ready":
            assert isinstance(entry, dict), "documents_ready must map checkbox fields"
            assert set(entry["fields"]) == set(DOCUMENT_FIELDS)
            for choice, pdf_field in DOCUMENT_FIELDS.items():
                assert entry["fields"][choice] == pdf_field
                assert pdf_field in fields
            continue
        if question_id in CHECKBOX_CHOICE_FIELDS:
            expected_fields = CHECKBOX_CHOICE_FIELDS[question_id]
            assert isinstance(entry, dict), f"{question_id} must map checkbox fields"
            assert entry.get("kind") == "choice_checkboxes"
            assert entry.get("state") == "ja"
            assert set(entry["fields"]) == set(expected_fields)
            for choice, pdf_field in expected_fields.items():
                assert entry["fields"][choice] == pdf_field
                assert pdf_field in fields
                assert "ja" in button_states(fields[pdf_field])
            continue
        assert isinstance(entry, dict), f"{question_id} must use structured mapping"
        assert entry["field"] == expected_field
        assert expected_field in fields


def test_button_states_exist_in_template():
    fields = template_fields()
    field_map = load("field_maps/darmstadt.json")
    for question_id in (
        "gender",
        "marital_status",
        "health_insurance_germany",
        "receives_benefits",
    ):
        entry = field_map.get(question_id)
        assert isinstance(entry, dict), f"{question_id} missing structured mapping"
        states = button_states(fields[entry["field"]])
        assert set(entry["states"].values()) <= states
        if question_id == "gender":
            assert set(entry["states"]) == {"maennlich", "weiblich"}
        elif question_id == "marital_status":
            assert set(entry["states"]) == {
                "ledig",
                "verheiratet",
                "getrennt_lebend",
                "geschieden",
                "verwitwet",
                "verpartnert",
            }
            assert entry["states"]["getrennt_lebend"] == "getrennt lebend"
        else:
            assert set(entry["states"]) == {"true", "false"}


def test_purpose_of_stay_checkboxes_use_on_state():
    fields = template_fields()
    entry = load("field_maps/darmstadt.json").get("purpose_of_stay")
    assert isinstance(entry, dict) and entry.get("kind") == "choice_checkboxes"
    assert entry.get("state") == "ja"
    for pdf_field in entry["fields"].values():
        assert "ja" in button_states(fields[pdf_field])


def test_multichoice_documents_use_checkbox_on_state():
    fields = template_fields()
    entry = load("field_maps/darmstadt.json").get("documents_ready")
    assert isinstance(entry, dict) and entry.get("kind") == "multichoice"
    assert entry.get("state") == "ja"
    for pdf_field in entry["fields"].values():
        assert "ja" in button_states(fields[pdf_field])


def test_fixtures_cover_visible_contract():
    nodes = load("questions.json")
    questions = all_questions(nodes)
    for name in ("test_clean.json", "test_warning.json"):
        answers = load(name)
        assert set(answers) <= set(questions), name
        visible = visible_question_ids(nodes, answers)
        for question_id, question in questions.items():
            if question_id in visible:
                assert question_id in answers, (name, question_id)
                assert_answer_value(question, answers[question_id], (name, question_id))
            else:
                assert question_id not in answers, (name, question_id)


def test_fixture_keys_follow_visible_question_order():
    nodes = load("questions.json")
    for name in ("test_clean.json", "test_warning.json"):
        answers = load(name)
        visible = visible_question_ids(nodes, answers)
        expected = [q["id"] for q in iter_questions(nodes) if q["id"] in visible]
        assert list(answers) == expected, name


def test_clean_answers_do_not_trigger_warning():
    answers = load("test_clean.json")
    assert set(answers) == visible_question_ids(load("questions.json"), answers)
    assert answers["study_change_flag"] is False
    assert answers["blocked_account_ok"] is True
    assert not warning(answers)


def test_warning_answers_trigger_warning():
    answers = load("test_warning.json")
    assert warning(answers)


def warning(answers):
    return bool(answers["study_change_flag"]) or not answers["blocked_account_ok"]
