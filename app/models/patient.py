from sqlalchemy import Column, Date, DateTime, Integer, String, func
from sqlalchemy.orm import relationship

from app.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    gender = Column(String(50), nullable=False, server_default='Male')
    pregnant = Column(String(10), nullable=False, server_default='No')
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    health_checks = relationship(
        "HealthCheck",
        back_populates="patient",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

