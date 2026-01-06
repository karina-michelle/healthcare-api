from datetime import date

from app.services.note_parser import extract_encounter_date


def test_extract_encounter_date_valid():
    content = "SOAP Note - Encounter Date: 2024-01-15\nPatient presents with headache."
    result = extract_encounter_date(content)
    assert result == date(2024, 1, 15)


def test_extract_encounter_date_missing():
    content = "SOAP Note\nPatient presents with headache."
    result = extract_encounter_date(content)
    assert result is None


def test_extract_encounter_date_malformed():
    content = "Encounter Date: 2024-1-5\nPatient presents."
    result = extract_encounter_date(content)
    assert result is None


def test_extract_encounter_date_invalid_date():
    content = "Encounter Date: 2024-13-45\nPatient presents."
    result = extract_encounter_date(content)
    assert result is None


def test_extract_encounter_date_multiple_dates():
    content = """SOAP Note - Encounter Date: 2024-01-15
    Follow up from Encounter Date: 2024-01-10
    Patient presents with headache."""
    result = extract_encounter_date(content)
    assert result == date(2024, 1, 15)


def test_extract_encounter_date_with_extra_whitespace():
    content = "Encounter Date:   2024-06-20  \nPatient presents."
    result = extract_encounter_date(content)
    assert result == date(2024, 6, 20)
