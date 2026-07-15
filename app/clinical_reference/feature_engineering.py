from datetime import date
from typing import Dict, Any, List
from app.clinical_reference.models import PredictionPayload

def encode_gender(gender: str) -> int:
    """Encode gender: Male = 0, Female = 1"""
    if gender and gender.strip().title() == "Female":
        return 1
    return 0

def encode_pregnancy(pregnant: str) -> int:
    """Encode pregnancy: No = 0, Yes = 1"""
    if pregnant and pregnant.strip().title() == "Yes":
        return 1
    return 0

def encode_glucose_type(glucose_type: str) -> int:
    """Encode glucose test type: Fasting = 0, Random = 1, Post Meal = 2"""
    if not glucose_type:
        return 1
    gt = glucose_type.strip().title()
    if gt == "Fasting":
        return 0
    elif gt == "Post Meal" or "Meal" in gt or "PP" in gt:
        return 2
    return 1

def build_ml_feature_vector(
    age: float,
    gender: str,
    pregnant: str,
    glucose: float,
    glucose_type: str,
    haemoglobin: float,
    cholesterol: float
) -> List[float]:
    """
    Build numerical feature array for scikit-learn model:
    [age, gender_encoded, pregnant_encoded, glucose, glucose_type_encoded, haemoglobin, cholesterol]
    """
    return [
        float(age),
        float(encode_gender(gender)),
        float(encode_pregnancy(pregnant)),
        float(glucose),
        float(encode_glucose_type(glucose_type)),
        float(haemoglobin),
        float(cholesterol)
    ]

def generate_prediction_payload(
    age: float, 
    gender: str, 
    pregnant: str, 
    patient_category: str,
    glucose: float,
    glucose_type: str,
    glucose_status: str,
    haemoglobin: float,
    haemoglobin_status: str,
    cholesterol: float,
    cholesterol_status: str
) -> Dict[str, Any]:
    """Generate structured prediction payload dictionary for ML service API call"""
    payload = PredictionPayload(
        age=age,
        gender=gender,
        pregnant=pregnant,
        patient_category=patient_category,
        glucose=glucose,
        glucose_type=glucose_type,
        glucose_status=glucose_status,
        haemoglobin=haemoglobin,
        haemoglobin_status=haemoglobin_status,
        cholesterol=cholesterol,
        cholesterol_status=cholesterol_status
    )
    return payload.dict()
