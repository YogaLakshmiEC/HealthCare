import os

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.health_check import HealthCheck
from app.models.patient import Patient
from app.schemas.health_check import HealthCheckCreate, HealthCheckUpdate
from app.services import call_predict_service
from app.clinical_reference.validators import calculate_age
from app.clinical_reference.classifier import run_clinical_assessment

router = APIRouter(prefix="/api/health-checks", tags=["health-checks"])


@router.get("")
def list_health_checks(
    db: Session = Depends(get_db),
    q: str | None = Query(default=None),
    sort_by: str = Query(default="checked_at"),
    sort_order: str = Query(default="desc"),
):
    query = db.query(HealthCheck, Patient).join(Patient, Patient.id == HealthCheck.patient_id)
    if q:
        pattern = f"%{q}%"
        query = query.filter((Patient.full_name.like(pattern)) | (Patient.email.like(pattern)))
    sort_map = {
        "checked_at": HealthCheck.checked_at,
        "full_name": Patient.full_name,
        "email": Patient.email,
    }
    sort_column = sort_map.get(sort_by, HealthCheck.checked_at)
    if sort_order.lower() == "desc":
        sort_column = desc(sort_column)
    rows = []
    for health_check, patient in query.order_by(sort_column).all():
        rows.append(
            {
                "id": health_check.id,
                "patient_id": patient.id,
                "patient_name": patient.full_name,
                "email": patient.email,
                "glucose": health_check.glucose,
                "glucose_type": health_check.glucose_type,
                "haemoglobin": health_check.haemoglobin,
                "cholesterol": health_check.cholesterol,
                "pregnant": health_check.pregnant,
                "risk_category": health_check.risk_category,
                "remarks": health_check.remarks,
                "checked_at": health_check.checked_at,
            }
        )
    return rows


@router.get("/summary")
def health_check_summary(db: Session = Depends(get_db)):
    total_checks = db.query(HealthCheck).count()
    total_patients = db.query(Patient).count()
    return {"total_health_checks": total_checks, "total_patients": total_patients}


@router.put("/{health_check_id}")
async def update_health_check(health_check_id: int, payload: HealthCheckUpdate, db: Session = Depends(get_db)):
    health_check = db.query(HealthCheck).filter(HealthCheck.id == health_check_id).first()
    if not health_check:
        raise HTTPException(status_code=404, detail="health check not found")
        
    patient = db.query(Patient).filter(Patient.id == health_check.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="associated patient not found")
        
    if payload.pregnant != patient.pregnant:
        patient.pregnant = payload.pregnant
        
    age = calculate_age(patient.date_of_birth)
    assessment = run_clinical_assessment(
        age=age,
        gender=patient.gender,
        pregnant=payload.pregnant,
        glucose=payload.glucose,
        glucose_type=payload.glucose_type,
        haemoglobin=payload.haemoglobin,
        cholesterol=payload.cholesterol
    )
    
    rule_assessment = assessment["rule_assessment"]
    pred_payload = assessment["pred_payload"]
    
    risk_category = rule_assessment["health_status"]
    remarks = rule_assessment["remarks"]
    
    try:
        prediction = await call_predict_service(
            os.getenv("ML_API_URL", "http://localhost:8001"),
            pred_payload,
        )
        risk_category = prediction.get("risk_category", rule_assessment["health_status"])
        remarks = rule_assessment["remarks"]
        if prediction.get("explanation"):
            remarks += f"\n\n**AI Prediction Explanation:**\n{prediction['explanation']}"
        if prediction.get("recommendations"):
            recs_str = "\n".join(f"- {r}" for r in prediction["recommendations"])
            remarks += f"\n\n**AI Recommendations:**\n{recs_str}"
        if prediction.get("remarks"):
            remarks += f"\n\n*AI Disclaimer: {prediction.get('remarks')}*"
    except Exception as e:
        print(f"ML Service unavailable, using rule-based assessment fallback: {e}")
        remarks += "\n\n*(Note: AI/ML Prediction service is currently unavailable. Using demographic-based rule engine preliminary assessment.)*"
        
    health_check.glucose = payload.glucose
    health_check.glucose_type = payload.glucose_type
    health_check.haemoglobin = payload.haemoglobin
    health_check.cholesterol = payload.cholesterol
    health_check.pregnant = payload.pregnant
    health_check.risk_category = risk_category
    health_check.remarks = remarks
    
    db.commit()
    return {"id": health_check.id, "risk_category": health_check.risk_category, "remarks": health_check.remarks}


@router.delete("/{health_check_id}", status_code=204)
def delete_health_check(health_check_id: int, db: Session = Depends(get_db)):
    health_check = db.query(HealthCheck).filter(HealthCheck.id == health_check_id).first()
    if not health_check:
        raise HTTPException(status_code=404, detail="health check not found")
    db.delete(health_check)
    db.commit()
