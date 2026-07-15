from typing import List, Dict, Any
from app.clinical_reference.models import LabResult

def evaluate_health_rules(results: List[LabResult], category: str) -> Dict[str, Any]:
    # Extract status for each test
    hb_res = next((r for r in results if r.test_name == "Hemoglobin"), None)
    glucose_res = next((r for r in results if r.test_name == "Glucose"), None)
    cholesterol_res = next((r for r in results if r.test_name == "Total Cholesterol"), None)
    
    # Flags
    is_hb_low = hb_res.status == "Low Hemoglobin" if hb_res else False
    is_hb_high = hb_res.status == "High Hemoglobin" if hb_res else False
    is_hb_normal = hb_res.status == "Normal" if hb_res else True
    
    is_glucose_high = glucose_res.status in ["Prediabetes", "Diabetes", "Possible Prediabetes", "Possible Diabetes"] if glucose_res else False
    is_glucose_normal = glucose_res.status in ["Normal", "Low"] if glucose_res else True
    
    is_cholesterol_high = cholesterol_res.status in ["Borderline High", "High"] if cholesterol_res else False
    is_cholesterol_normal = cholesterol_res.status == "Desirable" if cholesterol_res else True
    
    health_status = "Healthy"
    reasons = []
    
    # 1. Check critical/emergency criteria first
    is_critical_hb = hb_res.value < 9.0 if hb_res else False  # Extremely low Hb
    is_critical_glucose = glucose_res.value >= 250.0 if glucose_res else False  # Very high glucose
    is_critical_cholesterol = cholesterol_res.value >= 280.0 if cholesterol_res else False  # Very high cholesterol
    
    if is_critical_hb or is_critical_glucose or is_critical_cholesterol:
        health_status = "Immediate Medical Evaluation Recommended"
        if is_critical_hb:
            reasons.append(f"Hemoglobin is critically low ({hb_res.value} {hb_res.unit})")
        if is_critical_glucose:
            reasons.append(f"Glucose level is critically high ({glucose_res.value} {glucose_res.unit})")
        if is_critical_cholesterol:
            reasons.append(f"Total cholesterol is critically elevated ({cholesterol_res.value} {cholesterol_res.unit})")
            
    # 2. Check standard combinations
    elif is_hb_low and is_glucose_high and is_cholesterol_high:
        health_status = "High Risk"
        reasons.append("Hemoglobin is low (anemia indicator)")
        reasons.append("Glucose level is elevated (diabetes indicator)")
        reasons.append("Total cholesterol is elevated (cardiovascular risk indicator)")
        
    elif is_hb_low and is_glucose_high and is_cholesterol_normal:
        health_status = "Possible Anemia with Hyperglycemia"
        reasons.append("Hemoglobin is below normal range")
        reasons.append("Glucose level exceeds normal range")
        
    elif is_hb_normal and is_glucose_high and is_cholesterol_high:
        health_status = "Possible Diabetes Risk with Hypercholesterolemia"
        reasons.append("Glucose level exceeds normal range")
        reasons.append("Total cholesterol is borderline high or high")
        
    elif is_hb_high and is_glucose_normal and is_cholesterol_high:
        health_status = "Hypercholesterolemia"
        reasons.append("Total cholesterol is elevated")
        reasons.append("Hemoglobin is above normal range")
        
    elif is_hb_low and is_glucose_normal and is_cholesterol_normal:
        health_status = "Possible Mild Anemia"
        reasons.append("Hemoglobin is below normal range")
        
    elif is_hb_normal and is_glucose_high and is_cholesterol_normal:
        health_status = "Possible Diabetes Risk"
        reasons.append("Glucose level exceeds normal range")
        
    elif is_hb_normal and is_glucose_normal and is_cholesterol_high:
        health_status = "Possible Hypercholesterolemia"
        reasons.append("Total cholesterol is borderline high or high")
        
    elif is_hb_high and is_glucose_normal and is_cholesterol_normal:
        health_status = "Elevated Hemoglobin"
        reasons.append("Hemoglobin is above normal range")
        
    else:
        health_status = "Healthy"
        reasons.append("All blood values are within their respective demographic normal limits")
        
    # Generate remarks
    remarks_parts = [
        f"Preliminary health status: **{health_status}** based on patient category **{category}**.",
        "Key reasons:"
    ]
    for r in reasons:
        remarks_parts.append(f"- {r}")
        
    remarks = "\n".join(remarks_parts)
    
    return {
        "health_status": health_status,
        "reasons": reasons,
        "remarks": remarks
    }
