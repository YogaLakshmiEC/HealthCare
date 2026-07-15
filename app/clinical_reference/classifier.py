import json
from pathlib import Path
from typing import Dict, Any, Tuple, List
from abc import ABC, abstractmethod

from app.clinical_reference.models import LabResult

CONFIG_PATH = Path(__file__).parent / "config" / "reference_ranges.json"
_RANGES_CONFIG = None

def get_ranges_config() -> Dict[str, Any]:
    global _RANGES_CONFIG
    if _RANGES_CONFIG is None:
        with open(CONFIG_PATH, "r") as f:
            _RANGES_CONFIG = json.load(f)
    return _RANGES_CONFIG

def detect_patient_category(age: float, gender: str, pregnant: str) -> str:
    gender_clean = gender.strip().title()
    pregnant_clean = pregnant.strip().title()
    
    if age < 1.0:
        return "Newborn"
    elif age <= 12.0:
        return "Child"
    elif age < 18.0:
        return "Adolescent"
    else:  # Adult
        if gender_clean == "Female" and pregnant_clean == "Yes":
            return "Pregnant Female"
        elif gender_clean == "Female":
            return "Adult Female"
        else:
            return "Adult Male"

class BaseClassifier(ABC):
    @abstractmethod
    def classify(self, value: float, category: str, config: Dict[str, Any], additional_context: Dict[str, Any] = None) -> LabResult:
        pass

class HemoglobinClassifier(BaseClassifier):
    def classify(self, value: float, category: str, config: Dict[str, Any], additional_context: Dict[str, Any] = None) -> LabResult:
        test_name = config.get("test_name", "Hemoglobin")
        unit = config.get("unit", "g/dL")
        categories = config.get("categories", {})
        
        ref = categories.get(category)
        if not ref:
            if category in ["Adult Male", "Adult Female", "Pregnant Female"]:
                ref = categories.get("Adult Female")
            else:
                ref = categories.get("Child")
        
        min_val = ref["min"]
        max_val = ref["max"]
        
        status = "Normal"
        severity = "Normal"
        
        if value < min_val:
            status = "Low Hemoglobin"
            deficit = min_val - value
            if deficit > 3.0:
                severity = "Severe"
            elif deficit > 1.5:
                severity = "Moderate"
            else:
                severity = "Mild"
        elif value > max_val:
            status = "High Hemoglobin"
            excess = value - max_val
            if excess > 3.0:
                severity = "Severe"
            elif excess > 1.5:
                severity = "Moderate"
            else:
                severity = "Mild"
                
        return LabResult(
            test_name=test_name,
            value=value,
            unit=unit,
            status=status,
            severity=severity,
            reference_range=f"{min_val} - {max_val}",
            patient_category=category
        )

class GlucoseClassifier(BaseClassifier):
    def classify(self, value: float, category: str, config: Dict[str, Any], additional_context: Dict[str, Any] = None) -> LabResult:
        test_name = config.get("test_name", "Glucose")
        unit = config.get("unit", "mg/dL")
        
        glucose_type = additional_context.get("glucose_type", "Random") if additional_context else "Random"
        categories = config.get("categories", {})
        type_config = categories.get(glucose_type, {})
        
        status = "Normal"
        severity = "Normal"
        ref_range_str = ""
        
        if glucose_type == "Fasting":
            ref = type_config.get(category)
            if not ref:
                if category in ["Adult Male", "Adult Female", "Pregnant Female", "Adolescent"]:
                    ref = type_config.get("Adult Male")
                else:
                    ref = type_config.get("Child")
            
            min_val = ref["min"]
            max_val = ref["max"]
            ref_range_str = f"{min_val} - {max_val}"
            
            if value < min_val:
                status = "Low"
                severity = "Mild" if (min_val - value) < 10 else "Moderate"
            elif value <= max_val:
                status = "Normal"
                severity = "Normal"
            elif value <= 125:
                status = "Prediabetes"
                severity = "Moderate"
            else:
                status = "Diabetes"
                severity = "Severe"
                if value >= 250:
                    severity = "Critical"
                    
        elif glucose_type == "Random":
            ref = type_config.get("default")
            ref_range_str = "< 140"
            
            if value < 140:
                status = "Normal"
                severity = "Normal"
            elif value <= 199:
                status = "Possible Prediabetes"
                severity = "Moderate"
            else:
                status = "Possible Diabetes"
                severity = "Severe"
                if value >= 250:
                    severity = "Critical"
                    
        elif glucose_type == "Post Meal":
            ref = type_config.get("default")
            ref_range_str = "< 140"
            
            if value < 140:
                status = "Normal"
                severity = "Normal"
            elif value <= 199:
                status = "Prediabetes"
                severity = "Moderate"
            else:
                status = "Diabetes"
                severity = "Severe"
                if value >= 250:
                    severity = "Critical"
                    
        return LabResult(
            test_name=test_name,
            value=value,
            unit=unit,
            status=status,
            severity=severity,
            reference_range=ref_range_str,
            patient_category=category
        )

class CholesterolClassifier(BaseClassifier):
    def classify(self, value: float, category: str, config: Dict[str, Any], additional_context: Dict[str, Any] = None) -> LabResult:
        test_name = config.get("test_name", "Total Cholesterol")
        unit = config.get("unit", "mg/dL")
        categories = config.get("categories", {})
        
        if category in ["Child", "Newborn"]:
            ref = categories.get("Child")
        else:
            ref = categories.get("default")
            
        max_normal = ref["max"]
        
        status = "Desirable"
        severity = "Normal"
        
        if value < max_normal:
            status = "Desirable"
            severity = "Normal"
        elif value <= 239:
            status = "Borderline High"
            severity = "Moderate"
        else:
            status = "High"
            severity = "Severe"
            if value >= 300:
                severity = "Critical"
                
        return LabResult(
            test_name=test_name,
            value=value,
            unit=unit,
            status=status,
            severity=severity,
            reference_range=f"< {int(max_normal) + 1}",
            patient_category=category
        )

CLASSIFIER_REGISTRY: Dict[str, BaseClassifier] = {
    "hemoglobin": HemoglobinClassifier(),
    "glucose": GlucoseClassifier(),
    "cholesterol": CholesterolClassifier(),
}

def classify_test_value(test_key: str, value: float, category: str, additional_context: Dict[str, Any] = None) -> LabResult:
    config = get_ranges_config()
    test_config = config.get(test_key)
    if not test_config:
        raise ValueError(f"No clinical reference config found for lab test: '{test_key}'")
        
    classifier = CLASSIFIER_REGISTRY.get(test_key)
    if not classifier:
        # Extensibility fallback: if configuration exists but no custom classifier class,
        # we can perform a simple min-max range check classifier
        return _generic_classify(test_key, value, category, test_config)
        
    return classifier.classify(value, category, test_config, additional_context)

def _generic_classify(test_key: str, value: float, category: str, test_config: Dict[str, Any]) -> LabResult:
    test_name = test_config.get("test_name", test_key.capitalize())
    unit = test_config.get("unit", "")
    categories = test_config.get("categories", {})
    
    ref = categories.get(category) or categories.get("default")
    if not ref:
        raise ValueError(f"No category config found for '{category}' in test '{test_key}'")
        
    min_val = ref.get("min", 0.0)
    max_val = ref.get("max", 999999.0)
    
    status = "Normal"
    severity = "Normal"
    if value < min_val:
        status = "Low"
        severity = "Mild"
    elif value > max_val:
        status = "High"
        severity = "Mild"
        
    return LabResult(
        test_name=test_name,
        value=value,
        unit=unit,
        status=status,
        severity=severity,
        reference_range=f"{min_val} - {max_val}",
        patient_category=category
    )

def run_clinical_assessment(
    age: float,
    gender: str,
    pregnant: str,
    glucose: float,
    glucose_type: str,
    haemoglobin: float,
    cholesterol: float
) -> Dict[str, Any]:
    from app.clinical_reference.rule_engine import evaluate_health_rules
    from app.clinical_reference.feature_engineering import generate_prediction_payload
    
    category = detect_patient_category(age, gender, pregnant)
    
    hb_res = classify_test_value("hemoglobin", haemoglobin, category)
    glucose_res = classify_test_value("glucose", glucose, category, {"glucose_type": glucose_type})
    cholesterol_res = classify_test_value("cholesterol", cholesterol, category)
    
    results = [hb_res, glucose_res, cholesterol_res]
    rule_assessment = evaluate_health_rules(results, category)
    
    pred_payload = generate_prediction_payload(
        age=age,
        gender=gender,
        pregnant=pregnant,
        patient_category=category,
        glucose=glucose,
        glucose_type=glucose_type,
        glucose_status=glucose_res.status,
        haemoglobin=haemoglobin,
        haemoglobin_status=hb_res.status,
        cholesterol=cholesterol,
        cholesterol_status=cholesterol_res.status
    )
    
    return {
        "category": category,
        "results": results,
        "rule_assessment": rule_assessment,
        "pred_payload": pred_payload
    }
