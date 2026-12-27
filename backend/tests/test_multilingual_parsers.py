"""Independent Tamil, English, and Hindi deterministic parser & extraction tests."""

from __future__ import annotations

from app.db.seed_data import SEED_FORM_TEMPLATES
from app.services.form_service import extract_fields_from_utterance
from app.services.parsers.common import format_dmy, format_inr
from app.services.parsers.en_parser import parse_english_number
from app.services.parsers.hi_parser import parse_hindi_number
from app.services.parsers.ta_parser import parse_tamil_number


INCOME_TPL = SEED_FORM_TEMPLATES[0]


def test_indian_number_and_date_formatting():
    assert format_inr(120000) == "₹1,20,000"
    assert format_inr(10000) == "₹10,000"
    assert format_dmy("2008-01-12") == "12/01/2008"


def test_tamil_spoken_dob_and_income_examples():
    r_dob = extract_fields_from_utterance(
        INCOME_TPL,
        "என் பிறந்த தேதி பன்னிரண்டு ஜனவரி இரண்டாயிரத்து எட்டு",
        {},
        "ta",
    )
    assert r_dob["extracted_fields"]["date_of_birth"] == "2008-01-12"
    assert r_dob["display_values"]["date_of_birth"] == "12/01/2008"
    assert "ta" in r_dob["detected_languages"]

    r_inc = extract_fields_from_utterance(
        INCOME_TPL,
        "என்னுடைய வருட வருமானம் ஒரு லட்சத்து இருபதாயிரம்",
        {},
        "ta",
    )
    assert r_inc["extracted_fields"]["annual_family_income"] == 120000
    assert r_inc["display_values"]["annual_family_income"] == "₹1,20,000"

    # Tamil monthly -> derived annual flagged for confirmation
    r_mon = extract_fields_from_utterance(
        INCOME_TPL,
        "என் மாத வருமானம் பத்தாயிரம்",
        {},
        "ta",
    )
    assert r_mon["extracted_fields"]["annual_family_income"] == 120000
    assert any(c["field"] == "annual_family_income" for c in r_mon["confirmation_required"])
    assert parse_tamil_number("இரண்டு லட்சத்து ஐம்பதாயிரம்") == 250000


def test_english_spoken_numbers_multi_field_and_correction():
    assert parse_english_number("one lakh twenty thousand") == 120000
    assert parse_english_number("two thousand eight") == 2008

    r_inc = extract_fields_from_utterance(
        INCOME_TPL,
        "My annual income is one lakh twenty thousand",
        {},
        "en",
    )
    assert r_inc["extracted_fields"]["annual_family_income"] == 120000
    assert r_inc["display_values"]["annual_family_income"] == "₹1,20,000"

    r_multi = extract_fields_from_utterance(
        INCOME_TPL,
        "My name is S. Arun Kumar, father Sundaram, born 12 January 2008, mobile 9876543210, house no 14 Gandhi Street Coimbatore Tamil Nadu PIN 641001, annual income one lakh twenty thousand, farmer for scholarship",
        {},
        "en",
    )
    ef = r_multi["extracted_fields"]
    assert ef["applicant_name"] == "S. Arun Kumar"
    assert ef["parent_or_spouse_name"] == "Sundaram"
    assert ef["date_of_birth"] == "2008-01-12"
    assert ef["mobile_number"] == "9876543210"
    assert ef["district"] == "Coimbatore"
    assert ef["annual_family_income"] == 120000
    assert ef["income_source"] == "Agriculture"
    assert ef["purpose"] == "College Scholarship"
    assert "House No" not in ef["address"]
    assert "Gandhi Street" in ef["address"]
    assert "641001" in ef["address"]

    # Session memory + explicit voice correction preserves other fields
    r_fix = extract_fields_from_utterance(
        INCOME_TPL,
        "Actually change district to Madurai",
        r_multi["merged_values"],
        "en",
    )
    assert r_fix["is_correction"] is True
    assert r_fix["merged_values"]["district"] == "Madurai"
    assert r_fix["merged_values"]["applicant_name"] == "S. Arun Kumar"
    assert r_fix["merged_values"]["annual_family_income"] == 120000


def test_hindi_spoken_income_and_multi_field():
    assert parse_hindi_number("एक लाख बीस हजार") == 120000
    r_inc = extract_fields_from_utterance(
        INCOME_TPL,
        "मेरी वार्षिक आय एक लाख बीस हजार है",
        {},
        "hi",
    )
    assert r_inc["extracted_fields"]["annual_family_income"] == 120000
    assert r_inc["display_values"]["annual_family_income"] == "₹1,20,000"
    assert "hi" in r_inc["detected_languages"]

    r_multi = extract_fields_from_utterance(
        INCOME_TPL,
        "मेरा नाम राहुल शर्मा जन्म 12 जनवरी 2008 मोबाइल 9876543210 वार्षिक आय एक लाख बीस हजार किसान",
        {},
        "hi",
    )
    ef = r_multi["extracted_fields"]
    assert ef["applicant_name"] == "राहुल शर्मा"
    assert ef["date_of_birth"] == "2008-01-12"
    assert ef["mobile_number"] == "9876543210"
    assert ef["annual_family_income"] == 120000
    assert ef["income_source"] == "Agriculture"


def test_never_invents_missing_fields_and_fast_latency():
    res = extract_fields_from_utterance(INCOME_TPL, "hello how are you today", {}, "en")
    assert res["extracted_fields"] == {}
    assert res["llm_used"] is False
    assert res["timings_ms"]["parser_ms"] < 50.0
