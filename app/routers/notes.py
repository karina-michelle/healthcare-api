from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.note import PatientNote
from app.models.patient import Patient
from app.schemas.note import PaginatedNoteResponse, PatientNoteResponse
from app.services.note_parser import extract_encounter_date

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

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
        # Check file size
        file_content = await file.read()
        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB",
            )
        try:
            note_content = file_content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400, detail="File must be UTF-8 encoded text"
            ) from None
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
            status_code=400,
            detail="Note must contain valid 'Encounter Date: YYYY-MM-DD'",
        )

    db_record = PatientNote(
        patient_id=patient.id,
        note_date=note_date,
        note_type=note_type,
        note_text=note_content,
    )
    try:
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
    except Exception:
        db.rollback()
        raise
    return db_record


@router.get("/", response_model=PaginatedNoteResponse)
def list_notes(
    patient_mrn: str | None = None,
    skip: int = Query(0, ge=0, description="Records to skip (Offset)"),
    limit: int = Query(10, ge=1, le=100, description="Records to return (Page Size)"),
    db: Session = Depends(get_db),
):
    """List patient notes with pagination."""
    query = db.query(PatientNote).options(joinedload(PatientNote.patient))
    if patient_mrn:
        query = query.join(Patient).filter(Patient.mrn == patient_mrn)

    total = query.count()
    query = query.order_by(PatientNote.created_at.desc())
    items = query.offset(skip).limit(limit).all()

    return PaginatedNoteResponse(
        items=items,
        total=total,
        page=(skip // limit) + 1,
        page_size=limit,
    )


@router.delete("/{note_id}", status_code=204)
def delete_record(note_id: UUID, db: Session = Depends(get_db)):
    """Delete a patient note by ID."""
    db_record = db.query(PatientNote).filter(PatientNote.id == note_id).first()
    if not db_record:
        raise HTTPException(status_code=404, detail="Patient note not found")

    try:
        db.delete(db_record)
        db.commit()
    except Exception:
        db.rollback()
        raise
