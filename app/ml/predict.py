from pathlib import Path

import joblib

MODEL_PATH = Path(__file__).with_name("model.pkl")
_MODEL = None


def load_model(path: Path = MODEL_PATH):
    global _MODEL
    if _MODEL is None:
        if not path.exists():
            from app.ml.train_model import train_and_save_model

            train_and_save_model(path)
        _MODEL = joblib.load(path)
    return _MODEL


def _remark_for_category(category: str) -> str:
    remarks = {
        "Healthy": "All blood values are within normal ranges.",
        "Mild Anemia": "Hemoglobin is slightly below normal.",
        "Anemia + Hyperglycemia": "Low hemoglobin and elevated glucose levels detected.",
        "Diabetes Risk + High Cholesterol": "Elevated glucose and cholesterol levels detected.",
        "Hypercholesterolemia": "Cholesterol is above normal levels.",
        "High Risk": "Multiple elevated risk factors detected.",
        "Immediate Medical Evaluation Recommended": "Critical values detected requiring immediate clinical review."
    }
    return remarks.get(category, "Review required.")


def predict_risk(
    age: float,
    gender: str,
    pregnant: str,
    glucose: float,
    glucose_type: str,
    haemoglobin: float,
    cholesterol: float
):
    from app.clinical_reference.feature_engineering import build_ml_feature_vector
    model = load_model()
    features = build_ml_feature_vector(
        age, gender, pregnant, glucose, glucose_type, haemoglobin, cholesterol
    )
    category = model.predict([features])[0]
    return {
        "risk_category": str(category),
        "remarks": _remark_for_category(str(category)),
    }

