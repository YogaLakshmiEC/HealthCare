from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

def _validate_numeric_range(name: str, value: float, low: float, high: float) -> float:
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return value


class PatientCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    date_of_birth: date
    email: EmailStr
    gender: str
    pregnant: str = Field(default="No")
    glucose: float
    glucose_type: str = Field(default="Random")
    haemoglobin: float
    cholesterol: float

    @field_validator("full_name")
    @classmethod
    def strip_full_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("full_name cannot be empty")
        return value

    @field_validator("date_of_birth")
    @classmethod
    def dob_not_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("date_of_birth cannot be in the future")
        return value

    @model_validator(mode="after")
    def validate_all_fields(self) -> "PatientCreate":
        from app.clinical_reference.validators import validate_patient_demographics, validate_lab_values
        validate_patient_demographics(self.gender, self.pregnant, self.date_of_birth)
        validate_lab_values(self.glucose, self.haemoglobin, self.cholesterol, self.glucose_type)
        return self


class PatientUpdate(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    date_of_birth: date
    email: EmailStr
    gender: str
    pregnant: str = Field(default="No")
    glucose: float
    glucose_type: str = Field(default="Random")
    haemoglobin: float
    cholesterol: float

    @field_validator("full_name")
    @classmethod
    def strip_full_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("full_name cannot be empty")
        return value

    @field_validator("date_of_birth")
    @classmethod
    def dob_not_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("date_of_birth cannot be in the future")
        return value

    @model_validator(mode="after")
    def validate_all_fields(self) -> "PatientUpdate":
        from app.clinical_reference.validators import validate_patient_demographics, validate_lab_values
        validate_patient_demographics(self.gender, self.pregnant, self.date_of_birth)
        validate_lab_values(self.glucose, self.haemoglobin, self.cholesterol, self.glucose_type)
        return self


class PatientRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    date_of_birth: date
    email: EmailStr
    gender: str
    pregnant: str
    created_at: datetime


class PatientSummary(BaseModel):
    id: int
    full_name: str
    date_of_birth: date
    email: EmailStr
    gender: str
    pregnant: str


