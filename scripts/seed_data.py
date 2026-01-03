"""
Seed script to populate the database with sample patient data.
Uses LLM to generate realistic patient notes, or loads from existing JSON file.

Usage:
    python scripts/seed_data.py              # Use existing JSON or generate new
    python scripts/seed_data.py --regenerate # Force regenerate JSON file
"""

from datetime import datetime
import json
import sys
from pathlib import Path

from google import genai
import openai
import anthropic

from app.config import get_settings
from app.database import SessionLocal, engine
from app.models import Patient, PatientNote
from app.database import Base


SEED_DATA_FILE = Path(__file__).parent / "seed_data.json"


GENERATION_PROMPT = """Generate 25 sample patient medical notes as a JSON array.
Each object should have these fields:
- patient_mrn: A unique medical record number (format: "patient--XXX" where X is a digit)
- patient_first_name: A realistic first name
- patient_last_name: A realistic last name
- patient_dob: Date of birth in YYYY-MM-DD format (ages should range from 18-85)
- note_text: A realistic medical encounter note (2-4 sentences) that MUST start with "SOAP Note - Encounter Date: YYYY-MM-DD" followed by the clinical content in the SOAP format. Use dates from 2024.

Include follow up visit notes for some of the patients. Not all notes should be for new patients.

Return ONLY the JSON array, no other text or markdown formatting.

Example format:
[
  {
    "patient_mrn": "patient--001",
    "patient_first_name": "John",
    "patient_last_name": "Smith",
    "patient_dob": "1965-03-15",
    "note_text": "SOAP Note - Encounter Date: 2023-10-01\nPatient: patient--001\n\nS: 59yo male presents for routine BP check. Reports occasional headaches in the morning. Denies chest pain or SOB. admits to stopping Lisinopril 2 months ago because he \"felt fine.\"\n\nO:\nVitals: BP 162/98 mmHg, HR 82, Wt 215 lbs.\nCV: RRR, no murmurs.\nExt: 1+ pitting edema b/l.\n\nA:\n1. Essential Hypertension, uncontrolled secondary to non-compliance.\n\nP:\n1. Restart Lisinopril 20mg PO daily.\n2. Add HCTZ 12.5mg PO daily.\n3. Ordered CMP, Lipid panel.\n4. Strict counseling on medication adherence.\n5. Return in 4 weeks for BP check.\n\nSigned:\nDr. Sarah Lin, MD"
  }
]"""


def generate_sample_data(settings) -> list[dict]:
    """Generate sample patient data using available LLM provider."""
    print("Generating sample data using LLM...")

    if settings.gemini_api_key:
        print("Using Gemini API...")
        client = genai.Client(api_key=settings.gemini_api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash", contents=GENERATION_PROMPT
        )
        content = response.text

    elif settings.openai_api_key:
        print("Using OpenAI API...")
        client = openai.OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": GENERATION_PROMPT}],
        )
        content = response.choices[0].message.content

    elif settings.anthropic_api_key:
        print("Using Anthropic API...")
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            messages=[{"role": "user", "content": GENERATION_PROMPT}],
        )
        content = response.content[0].text

    else:
        raise RuntimeError(
            "No LLM API key configured. Set GEMINI_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY."
        )

    # Clean up response - remove markdown code blocks if present
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1]  # Remove first line
    if content.endswith("```"):
        content = content.rsplit("\n", 1)[0]  # Remove last line
    if content.startswith("json"):
        content = content[4:].strip()

    return json.loads(content)


def seed_database(data: list[dict]):
    """Insert generated data into database."""
    print(f"Seeding database with {len(data)} patient records...")

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        if db.query(Patient).first():
            print("Data already exists. Skipping seed.")
            sys.exit(0)
        patients_created = 0
        notes_created = 0

        for record in data:
            existing = (
                db.query(Patient).filter(Patient.mrn == record["patient_mrn"]).first()
            )

            if existing:
                patient = existing
                print(
                    f"  Patient {record['patient_mrn']} already exists, adding note..."
                )
            else:
                patient = Patient(
                    mrn=record["patient_mrn"],
                    first_name=record["patient_first_name"],
                    last_name=record["patient_last_name"],
                    date_of_birth=datetime.strptime(
                        record["patient_dob"], "%Y-%m-%d"
                    ).date(),
                )
                db.add(patient)
                db.flush()
                patients_created += 1
                print(
                    f"  Created patient: {patient.mrn} - {patient.first_name} {patient.last_name}"
                )

            # Extract note date from content
            note_text = record["note_text"]
            note_date = None
            if "Encounter Date:" in note_text:
                import re

                match = re.search(r"Encounter Date:\s*(\d{4}-\d{2}-\d{2})", note_text)
                if match:
                    note_date = datetime.strptime(match.group(1), "%Y-%m-%d").date()

            if not note_date:
                from datetime import date

                note_date = date.today()

            note = PatientNote(
                patient_id=patient.id,
                note_date=note_date,
                note_type="encounter",
                note_text=note_text,
            )
            db.add(note)
            notes_created += 1

        db.commit()
        print("\nSeeding complete!")
        print(f"  Patients created: {patients_created}")
        print(f"  Notes created: {notes_created}")

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def load_seed_data() -> list[dict]:
    """Load seed data from JSON file."""
    print(f"Loading seed data from {SEED_DATA_FILE}...")
    with open(SEED_DATA_FILE) as f:
        return json.load(f)


def save_seed_data(data: list[dict]):
    """Save seed data to JSON file."""
    print(f"Saving seed data to {SEED_DATA_FILE}...")
    with open(SEED_DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def has_llm_api_key(settings) -> bool:
    """Check if any LLM API key is configured."""
    return bool(
        settings.gemini_api_key or settings.openai_api_key or settings.anthropic_api_key
    )


def main():
    settings = get_settings()
    regenerate = "--regenerate" in sys.argv

    # Check if seed data file exists
    if SEED_DATA_FILE.exists() and not regenerate:
        print(f"Found existing seed data file: {SEED_DATA_FILE}")
        data = load_seed_data()
    else:
        # Check if we can generate data
        if not has_llm_api_key(settings):
            print("No seed data file found and no LLM API key configured.")
            print(
                "Set GEMINI_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY to generate seed data."
            )
            print("Skipping database seeding.")
            return

        if regenerate:
            print("Regenerating seed data...")
        else:
            print("No seed data file found, generating new data...")

        # Generate data using LLM
        data = generate_sample_data(settings)
        save_seed_data(data)

    print(f"Loaded {len(data)} records")

    # Seed database
    seed_database(data)


if __name__ == "__main__":
    main()
