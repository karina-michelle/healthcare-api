from pydantic import BaseModel
from datetime import date, datetime
from uuid import UUID

class PatientBase(BaseModel):
    mrn: str
    first_name: str
    last_name: str
    date_of_birth: date


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    date_of_birth: date | None = None


class PatientResponse(PatientBase):
    id: UUID
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


class PaginatedPatientResponse(BaseModel):
    items: list[PatientResponse]
    total: int
    page: int
    page_size: int
