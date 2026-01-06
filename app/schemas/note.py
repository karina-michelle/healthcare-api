from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PatientNoteBase(BaseModel):
    note_date: date
    note_type: str
    note_text: str | None = None


class PatientNoteCreate(PatientNoteBase):
    patient_id: UUID


class PatientNoteResponse(PatientNoteBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    patient_id: UUID
    created_at: datetime
    patient_mrn: str | None = None


class PaginatedNoteResponse(BaseModel):
    items: list[PatientNoteResponse]
    total: int
    page: int
    page_size: int
