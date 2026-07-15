from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.database import Base


class HealthCheck(Base):
    __tablename__ = "health_checks"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    glucose = Column(Float, nullable=False)
    glucose_type = Column(String(50), nullable=False, server_default='Random')
    haemoglobin = Column(Float, nullable=False)
    cholesterol = Column(Float, nullable=False)
    pregnant = Column(String(10), nullable=False, server_default='No')
    risk_category = Column(String(100), nullable=False)
    remarks = Column(Text, nullable=False)
    checked_at = Column(DateTime, server_default=func.now(), nullable=False)

    patient = relationship("Patient", back_populates="health_checks")

