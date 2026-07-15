from datetime import date

def calculate_age(dob: date) -> float:
    today = date.today()
    days = (today - dob).days
    if days < 0:
        raise ValueError("Date of birth cannot be in the future.")
    return round(days / 365.25, 2)

def validate_patient_demographics(gender: str, pregnant: str, dob: date) -> float:
    # Normalize inputs
    if not gender:
        raise ValueError("Gender is mandatory.")
    
    gender_clean = gender.strip().title()
    if gender_clean not in ["Male", "Female"]:
        raise ValueError("Gender must be either 'Male' or 'Female'.")
    
    # Calculate Age
    age = calculate_age(dob)
    
    # Normalize pregnant
    if isinstance(pregnant, bool):
        pregnant_clean = "Yes" if pregnant else "No"
    elif isinstance(pregnant, str):
        pregnant_clean = pregnant.strip().title()
    else:
        pregnant_clean = "No"

    if pregnant_clean not in ["Yes", "No"]:
        raise ValueError("Pregnancy status must be 'Yes' or 'No'.")
        
    if pregnant_clean == "Yes" and gender_clean != "Female":
        raise ValueError("Pregnancy status 'Yes' is only applicable for Female patients.")
        
    return age

def validate_lab_values(glucose: float, haemoglobin: float, cholesterol: float, glucose_type: str):
    # Glucose validations
    if glucose < 0:
        raise ValueError("Glucose cannot be negative.")
    if glucose < 20 or glucose > 600:
        raise ValueError(f"Glucose value {glucose} mg/dL is clinically impossible (must be between 20 and 600).")
    
    # Haemoglobin validations
    if haemoglobin < 0:
        raise ValueError("Haemoglobin cannot be negative.")
    if haemoglobin < 2.0 or haemoglobin > 30.0:
        raise ValueError(f"Haemoglobin value {haemoglobin} g/dL is clinically impossible (must be between 2.0 and 30.0).")
        
    # Cholesterol validations
    if cholesterol < 0:
        raise ValueError("Cholesterol cannot be negative.")
    if cholesterol < 50 or cholesterol > 600:
        raise ValueError(f"Cholesterol value {cholesterol} mg/dL is clinically impossible (must be between 50 and 600).")

    # Glucose type validation
    if not glucose_type:
        raise ValueError("Glucose test type is mandatory.")
    
    glucose_type_clean = glucose_type.strip().title()
    # Normalize Post Meal variations
    if "post" in glucose_type_clean.lower() or "meal" in glucose_type_clean.lower() or "pp" in glucose_type_clean.lower():
        glucose_type_clean = "Post Meal"
        
    if glucose_type_clean not in ["Fasting", "Random", "Post Meal"]:
        raise ValueError("Glucose test type must be 'Fasting', 'Random', or 'Post Meal'.")
        
    return glucose_type_clean
