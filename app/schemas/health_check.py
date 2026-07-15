from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def _validate_numeric_range(name: str, value: float, low: float, high: float) -> float:
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return value


class HealthCheckCreate(BaseModel):
    glucose: float
    glucose_type: str = Field(default="Random")
    haemoglobin: float
    cholesterol: float
    pregnant: str = Field(default="No")

    @model_validator(mode="after")
    def validate_labs(self) -> "HealthCheckCreate":
        from app.clinical_reference.validators import validate_lab_values
        validate_lab_values(self.glucose, self.haemoglobin, self.cholesterol, self.glucose_type)
        return self


class HealthCheckUpdate(HealthCheckCreate):
    pass


class ComparisonItem(BaseModel):
    metric: str
    previous: float | None
    current: float
    direction: str
    delta: float | None
    summary: str


class ComparisonSummary(BaseModel):
    risk_category_changed: bool
    risk_category_previous: str | None
    risk_category_current: str
    items: list[ComparisonItem]
    plain_english: str


class HealthCheckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    glucose: float
    glucose_type: str
    haemoglobin: float
    cholesterol: float
    pregnant: str
    risk_category: str
    remarks: str
    checked_at: datetime


class HealthCheckWithPatient(BaseModel):
    id: int
    patient_id: int
    patient_name: str
    email: str
    glucose: float
    glucose_type: str
    haemoglobin: float
    cholesterol: float
    pregnant: str
    risk_category: str
    remarks: str
    checked_at: datetime

