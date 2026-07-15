import os

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.health_check import HealthCheck
from app.models.patient import Patient
from app.schemas.health_check import ComparisonSummary, HealthCheckCreate
from app.schemas.patient import PatientCreate, PatientUpdate
from app.services import build_comparison, call_predict_service
from app.clinical_reference.validators import calculate_age
from app.clinical_reference.classifier import run_clinical_assessment

router = APIRouter(prefix="/api/patients", tags=["patients"])


def _get_patient_by_email(db: Session, email: str) -> Patient | None:
    return db.query(Patient).filter(Patient.email == email).first()


@router.get("")
def list_patients(
    db: Session = Depends(get_db),
    q: str | None = Query(default=None),
    sort_by: str = Query(default="id"),
    sort_order: str = Query(default="asc"),
):
    """List all patients with optional filtering and sorting"""
    query = db.query(Patient)
    if q:
        pattern = f"%{q}%"
        query = query.filter((Patient.full_name.like(pattern)) | (Patient.email.like(pattern)))
    
    sort_map = {
        "id": Patient.id,
        "full_name": Patient.full_name,
        "email": Patient.email,
        "risk_category": Patient.id,  # Will be added as a separate field in response
    }
    sort_column = sort_map.get(sort_by, Patient.id)
    if sort_order.lower() == "desc":
        sort_column = desc(sort_column)
    
    rows = []
    for patient in query.order_by(sort_column).all():
        # Get latest health check
        latest_check = (
            db.query(HealthCheck)
            .filter(HealthCheck.patient_id == patient.id)
            .order_by(desc(HealthCheck.checked_at))
            .first()
        )
        rows.append({
            "id": patient.id,
            "full_name": patient.full_name,
            "date_of_birth": patient.date_of_birth,
            "email": patient.email,
            "gender": patient.gender,
            "pregnant": patient.pregnant,
            "risk_category": latest_check.risk_category if latest_check else "N/A",
        })
    return rows


@router.get("/{patient_id}")
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    """Get a single patient by ID"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Get latest health check
    latest_check = (
        db.query(HealthCheck)
        .filter(HealthCheck.patient_id == patient.id)
        .order_by(desc(HealthCheck.checked_at))
        .first()
    )
    
    response = {
        "id": patient.id,
        "full_name": patient.full_name,
        "date_of_birth": patient.date_of_birth,
        "email": patient.email,
        "gender": patient.gender,
        "pregnant": patient.pregnant,
    }
    
    if latest_check:
        response.update({
            "glucose": latest_check.glucose,
            "glucose_type": latest_check.glucose_type,
            "haemoglobin": latest_check.haemoglobin,
            "cholesterol": latest_check.cholesterol,
            "pregnant": latest_check.pregnant,
            "risk_category": latest_check.risk_category,
        })
    
    return response


@router.put("/{patient_id}")
async def update_patient(patient_id: int, payload: PatientUpdate, db: Session = Depends(get_db)):
    """Update patient information and health metrics"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Update patient info
    patient.full_name = payload.full_name
    patient.date_of_birth = payload.date_of_birth
    patient.email = payload.email
    patient.gender = payload.gender
    patient.pregnant = payload.pregnant
    
    # Run clinical reference engine
    age = calculate_age(payload.date_of_birth)
    assessment = run_clinical_assessment(
        age=age,
        gender=payload.gender,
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
        ml_base = os.getenv("ML_API_URL", "http://localhost:8001")
        prediction = await call_predict_service(ml_base, pred_payload)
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
        
    try:
        health_check = HealthCheck(
            patient_id=patient.id,
            glucose=payload.glucose,
            glucose_type=payload.glucose_type,
            haemoglobin=payload.haemoglobin,
            cholesterol=payload.cholesterol,
            pregnant=payload.pregnant,
            risk_category=risk_category,
            remarks=remarks,
        )
        db.add(health_check)
        db.commit()
        db.refresh(patient)
        db.refresh(health_check)
    except Exception:
        db.rollback()
        raise
    
    return {
        "id": patient.id,
        "full_name": patient.full_name,
        "date_of_birth": patient.date_of_birth,
        "email": patient.email,
        "gender": patient.gender,
        "pregnant": patient.pregnant,
        "glucose": health_check.glucose,
        "glucose_type": health_check.glucose_type,
        "haemoglobin": health_check.haemoglobin,
        "cholesterol": health_check.cholesterol,
        "risk_category": health_check.risk_category,
    }


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(patient_id: int, db: Session = Depends(get_db)):
    """Delete a patient and all associated health checks"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    db.delete(patient)
    db.commit()


@router.get("/by-email/{email}")
def get_patient_by_email(email: str, db: Session = Depends(get_db)):
    patient = _get_patient_by_email(db, email)
    if not patient:
        raise HTTPException(
            status_code=404,
            detail="No patient found with this email — please use New User instead",
        )
    return {
        "id": patient.id,
        "full_name": patient.full_name,
        "date_of_birth": patient.date_of_birth,
        "email": patient.email,
        "gender": patient.gender,
        "pregnant": patient.pregnant,
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_patient_and_first_check(payload: PatientCreate, db: Session = Depends(get_db)):
    if _get_patient_by_email(db, str(payload.email)):
        raise HTTPException(status_code=400, detail="email already exists")

    try:
        patient = Patient(
            full_name=payload.full_name,
            date_of_birth=payload.date_of_birth,
            email=str(payload.email),
            gender=payload.gender,
            pregnant=payload.pregnant
        )
        db.add(patient)
        db.flush()

        age = calculate_age(payload.date_of_birth)
        assessment = run_clinical_assessment(
            age=age,
            gender=payload.gender,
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
            ml_base = os.getenv("ML_API_URL", "http://localhost:8001")
            prediction = await call_predict_service(ml_base, pred_payload)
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

        health_check = HealthCheck(
            patient_id=patient.id,
            glucose=payload.glucose,
            glucose_type=payload.glucose_type,
            haemoglobin=payload.haemoglobin,
            cholesterol=payload.cholesterol,
            pregnant=payload.pregnant,
            risk_category=risk_category,
            remarks=remarks,
        )
        db.add(health_check)
        db.commit()
        db.refresh(patient)
        db.refresh(health_check)
    except Exception:
        db.rollback()
        raise

    comparison = build_comparison(None, health_check)
    return {
        "patient": {
            "id": patient.id,
            "full_name": patient.full_name,
            "date_of_birth": patient.date_of_birth,
            "email": patient.email,
            "gender": patient.gender,
            "pregnant": patient.pregnant,
        },
        "health_check": {
            "id": health_check.id,
            "patient_id": health_check.patient_id,
            "glucose": health_check.glucose,
            "glucose_type": health_check.glucose_type,
            "haemoglobin": health_check.haemoglobin,
            "cholesterol": health_check.cholesterol,
            "pregnant": health_check.pregnant,
            "risk_category": health_check.risk_category,
            "remarks": health_check.remarks,
            "checked_at": health_check.checked_at,
        },
        "comparison": comparison,
    }


@router.post("/{email}/health-checks")
async def append_health_check(email: str, payload: HealthCheckCreate, db: Session = Depends(get_db)):
    patient = _get_patient_by_email(db, email)
    if not patient:
        raise HTTPException(
            status_code=404,
            detail="No patient found with this email — please use New User instead",
        )

    previous = (
        db.query(HealthCheck).filter(HealthCheck.patient_id == patient.id).order_by(HealthCheck.checked_at.desc()).first()
    )
    # Sync pregnancy status on patient if different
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
        ml_base = os.getenv("ML_API_URL", "http://localhost:8001")
        prediction = await call_predict_service(ml_base, pred_payload)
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

    try:
        health_check = HealthCheck(
            patient_id=patient.id,
            glucose=payload.glucose,
            glucose_type=payload.glucose_type,
            haemoglobin=payload.haemoglobin,
            cholesterol=payload.cholesterol,
            pregnant=payload.pregnant,
            risk_category=risk_category,
            remarks=remarks,
        )
        db.add(health_check)
        db.commit()
        db.refresh(health_check)
    except Exception:
        db.rollback()
        raise
    comparison = build_comparison(previous, health_check)
    return {
        "patient": {
            "id": patient.id,
            "full_name": patient.full_name,
            "email": patient.email,
            "gender": patient.gender,
            "pregnant": patient.pregnant,
        },
        "health_check": {
            "id": health_check.id,
            "patient_id": health_check.patient_id,
            "glucose": health_check.glucose,
            "glucose_type": health_check.glucose_type,
            "haemoglobin": health_check.haemoglobin,
            "cholesterol": health_check.cholesterol,
            "pregnant": health_check.pregnant,
            "risk_category": health_check.risk_category,
            "remarks": health_check.remarks,
            "checked_at": health_check.checked_at,
        },
        "comparison": comparison,
    }
