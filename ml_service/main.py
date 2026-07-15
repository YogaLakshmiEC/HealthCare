from fastapi import FastAPI
from pydantic import BaseModel

from app.ml.predict import predict_risk

app = FastAPI(title="ML Prediction Service", version="1.0.0")


class PredictRequest(BaseModel):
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


@app.post("/predict")
def predict(payload: PredictRequest):
    return predict_risk(
        payload.age,
        payload.gender,
        payload.pregnant,
        payload.glucose,
        payload.glucose_type,
        payload.haemoglobin,
        payload.cholesterol
    )

