from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import Settings
from app.database import Base, get_db
from app.main import app
from app.models.note import PatientNote
from app.models.patient import Patient

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def sample_patient(db):
    """Create a sample patient for testing."""
    patient = Patient(
        mrn="TEST-001",
        first_name="John",
        last_name="Doe",
        date_of_birth=date(1990, 1, 15),
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@pytest.fixture
def sample_note(db, sample_patient):
    """Create a sample note for testing."""
    note = PatientNote(
        patient_id=sample_patient.id,
        note_date=date(2024, 1, 15),
        note_type="encounter",
        note_text="SOAP Note - Encounter Date: 2024-01-15\nPatient presents with headache.",
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@pytest.fixture
def settings_no_api_key():
    """Settings with no LLM API keys configured."""
    return Settings(
        database_url="sqlite:///:memory:",
        secret_key="test-secret",
        gemini_api_key=None,
        openai_api_key=None,
        anthropic_api_key=None,
    )


@pytest.fixture
def settings_with_gemini():
    """Settings with Gemini API key configured."""
    return Settings(
        database_url="sqlite:///:memory:",
        secret_key="test-secret",
        gemini_api_key="fake-gemini-key",
        openai_api_key=None,
        anthropic_api_key=None,
    )


@pytest.fixture
def settings_with_openai():
    """Settings with OpenAI API key configured."""
    return Settings(
        database_url="sqlite:///:memory:",
        secret_key="test-secret",
        gemini_api_key=None,
        openai_api_key="fake-openai-key",
        anthropic_api_key=None,
    )


@pytest.fixture
def settings_with_anthropic():
    """Settings with Anthropic API key configured."""
    return Settings(
        database_url="sqlite:///:memory:",
        secret_key="test-secret",
        gemini_api_key=None,
        openai_api_key=None,
        anthropic_api_key="fake-anthropic-key",
    )
