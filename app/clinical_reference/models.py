from pydantic import BaseModel
from typing import List, Optional

class LabResult(BaseModel):
    test_name: str
    value: float
    unit: str
    status: str  # e.g., "Normal", "Low Hemoglobin", "Diabetes", etc.
    severity: str  # e.g., "Normal", "Mild", "Moderate", "Severe", "Critical"
    reference_range: str  # e.g., "12.0 - 15.5"
    patient_category: str

class ClinicalAssessment(BaseModel):
    patient_category: str
    results: List[LabResult]
    health_status: str
    remarks: str
    reasons: List[str]

class PredictionPayload(BaseModel):
    age: float
    gender: str
    pregnant: str
    patient_category: str
    glucose: float
    glucose_type: str
    glucose_status: str
    haemoglobin: float
    haemoglobin_status: str
    cholesterol: float
    cholesterol_status: str
