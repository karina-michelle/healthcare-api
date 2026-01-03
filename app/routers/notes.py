from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.note import PatientNote
from app.models.patient import Patient
from app.schemas.note import PatientNoteResponse
from app.services.note_parser import extract_encounter_date

router = APIRouter(prefix="/notes", tags=["patient notes"])


@router.post(
    "/upload/{patient_mrn}", response_model=PatientNoteResponse, status_code=201
)
async def upload_note(
    patient_mrn: str,
    file: UploadFile | None = File(None),
    content: str | None = Form(None),
    note_type: str = Form("note"),
    db: Session = Depends(get_db),
):
    """Upload a patient note via file or text content."""
    patient = db.query(Patient).filter(Patient.mrn == patient_mrn).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Get note content from file or form field
    if file:
        note_content = (await file.read()).decode("utf-8")
    elif content:
        note_content = content
    else:
        raise HTTPException(
            status_code=400, detail="Either file or content must be provided"
        )

    # Extract encounter date from note content
    note_date = extract_encounter_date(note_content)
    if not note_date:
        raise HTTPException(
            status_code=400, detail="Note must contain 'Encounter Date: YYYY-MM-DD'"
        )

    db_record = PatientNote(
        patient_id=patient.id,
        note_date=note_date,
        note_type=note_type,
        note_text=note_content,
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.get("/", response_model=list[PatientNoteResponse])
def list_notes(
    patient_mrn: str | None = None,
    skip: int = Query(0, ge=0, description="Records to skip (Offset)"),
    limit: int = Query(10, ge=1, le=100, description="Records to return (Page Size)"),
    db: Session = Depends(get_db),
):
    query = db.query(PatientNote).options(joinedload(PatientNote.patient))
    if patient_mrn:
        query = query.join(Patient).filter(Patient.mrn == patient_mrn)
    query = query.order_by(PatientNote.created_at.desc())
    return query.offset(skip).limit(limit).all()


@router.delete("/{note_id}", status_code=204)
def delete_record(note_id: int, db: Session = Depends(get_db)):
    db_record = db.query(PatientNote).filter(PatientNote.id == note_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Patient note not found")

    db.delete(db_record)
    db.commit()
