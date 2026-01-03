from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid6


class PatientNote(Base):
    __tablename__ = "patient_notes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid6.uuid7)
    patient_id = Column(UUID, ForeignKey("patients.id"), nullable=False, index=True)
    note_date = Column(Date, nullable=False)
    note_type = Column(String(100), nullable=False)
    note_text = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    patient = relationship("Patient", back_populates="patient_notes")

    @property
    def patient_mrn(self) -> str:
        return self.patient.mrn if self.patient else None