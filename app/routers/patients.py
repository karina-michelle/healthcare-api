from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models.note import PatientNote
from app.models.patient import Patient
from app.schemas.patient import (
    PaginatedPatientResponse,
    PatientCreate,
    PatientResponse,
    PatientUpdate,
)
from app.services.summary import SummaryServiceError, generate_summary

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("/", response_model=PaginatedPatientResponse)
def list_patients(
    first_name: str | None = None,
    last_name: str | None = None,
    skip: int = Query(0, ge=0, description="Records to skip (Offset)"),
    limit: int = Query(10, ge=1, le=100, description="Records to return (Page Size)"),
    db: Session = Depends(get_db),
):
    query = db.query(Patient)
    if first_name:
        query = query.filter(Patient.first_name.ilike(f"%{first_name}%"))
    if last_name:
        query = query.filter(Patient.last_name.ilike(f"%{last_name}%"))
    total = query.count()
    query = query.order_by(Patient.id.asc())

    items = query.offset(skip).limit(limit).all()
    return PaginatedPatientResponse(
        items=items,
        total=total,
        page=(skip // limit) + 1,
        page_size=limit,
    )


@router.get("/{mrn}", response_model=PatientResponse)
def get_patient(mrn: str, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.mrn == mrn).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.post("/", response_model=PatientResponse, status_code=201)
def create_patient(patient: PatientCreate, db: Session = Depends(get_db)):
    existing = db.query(Patient).filter(Patient.mrn == patient.mrn).first()
    if existing:
        raise HTTPException(
            status_code=409, detail="Patient with this MRN already exists"
        )
    db_patient = Patient(**patient.model_dump())
    try:
        db.add(db_patient)
        db.commit()
        db.refresh(db_patient)
    except Exception:
        db.rollback()
        raise
    return db_patient


@router.patch("/{mrn}", response_model=PatientResponse)
def update_patient(mrn: str, patient: PatientUpdate, db: Session = Depends(get_db)):
    db_patient = db.query(Patient).filter(Patient.mrn == mrn).first()
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    update_data = patient.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_patient, field, value)

    try:
        db.commit()
        db.refresh(db_patient)
    except Exception:
        db.rollback()
        raise
    return db_patient


@router.delete("/{mrn}", status_code=204)
def delete_patient(mrn: str, db: Session = Depends(get_db)):
    db_patient = db.query(Patient).filter(Patient.mrn == mrn).first()
    if not db_patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    try:
        db.delete(db_patient)
        db.commit()
    except Exception:
        db.rollback()
        raise


@router.get("/{mrn}/summary")
def get_patient_summary(mrn: str, db: Session = Depends(get_db)):
    """Generate an AI summary of patient notes. Auto-detects available LLM provider."""
    settings = get_settings()

    patient = db.query(Patient).filter(Patient.mrn == mrn).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    notes = db.query(PatientNote).filter(PatientNote.patient_id == patient.id).all()
    if not notes:
        raise HTTPException(status_code=404, detail="No notes found for patient")

    notes_text = "\n\n".join(
        f"[{note.note_date}] {note.note_type}: {note.note_text}" for note in notes
    )

    prompt = f"""Summarize the following patient medical notes into a concise clinical summary.
        Include key diagnoses, treatments, and relevant history.

        Patient: {patient.first_name} {patient.last_name} (MRN: {patient.mrn})

        Notes:
        {notes_text}"""

    try:
        summary = generate_summary(prompt, settings)
    except SummaryServiceError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e

    return {
        "patient_header": {
            "mrn": patient.mrn,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "date_of_birth": patient.date_of_birth,
        },
        "summary": summary,
    }
