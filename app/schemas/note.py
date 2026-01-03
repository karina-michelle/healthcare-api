from pydantic import BaseModel
from datetime import date, datetime
from uuid import UUID


class PatientNoteBase(BaseModel):
    note_date: date
    note_type: str
    note_text: str | None = None


class PatientNoteCreate(PatientNoteBase):
    patient_id: UUID
    pass


class PatientNoteResponse(PatientNoteBase):
    id: UUID
    patient_id: UUID
    created_at: datetime

    patient_mrn: str | None = None

    class Config:
        from_attributes = True
