from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

from app.clinical_reference.classifier import detect_patient_category
from app.clinical_reference.feature_engineering import build_ml_feature_vector

MODEL_PATH = Path(__file__).with_name("model.pkl")
RANDOM_STATE = 42


def build_training_data():
    rng = np.random.default_rng(RANDOM_STATE)
    rows = []
    labels = []
    
    categories = [
        {"label": "Healthy", "H": "Normal", "G": "Normal", "C": "Normal"},
        {"label": "Mild Anemia", "H": "Low", "G": "Normal", "C": "Normal"},
        {"label": "Anemia + Hyperglycemia", "H": "Low", "G": "High", "C": "Normal"},
        {"label": "Diabetes Risk + High Cholesterol", "H": "Normal", "G": "High", "C": "High"},
        {"label": "Hypercholesterolemia", "H": "High", "G": "Normal", "C": "High"},
        {"label": "High Risk", "H": "Low", "G": "High", "C": "High"},
        {"label": "Immediate Medical Evaluation Recommended", "H": "Very Low", "G": "High", "C": "High"},
    ]
    
    for cat in categories:
        for _ in range(150):
            age = float(rng.uniform(18.0, 80.0))
            gender = "Female" if rng.random() > 0.5 else "Male"
            pregnant = "No"
            glucose_type = "Fasting"
            
            # Hemoglobin
            if cat["H"] == "Normal":
                haemoglobin = float(rng.uniform(13.5, 17.5)) if gender == "Male" else float(rng.uniform(12.0, 15.5))
            elif cat["H"] == "Low":
                haemoglobin = float(rng.uniform(10.0, 13.4)) if gender == "Male" else float(rng.uniform(9.0, 11.9))
            elif cat["H"] == "High":
                haemoglobin = float(rng.uniform(17.6, 20.0)) if gender == "Male" else float(rng.uniform(15.6, 18.0))
            elif cat["H"] == "Very Low":
                haemoglobin = float(rng.uniform(5.0, 9.9)) if gender == "Male" else float(rng.uniform(5.0, 8.9))
                
            # Glucose (Fasting)
            if cat["G"] == "Normal":
                glucose = float(rng.uniform(70.0, 99.0))
            elif cat["G"] == "High":
                glucose = float(rng.uniform(126.0, 250.0))
                
            # Cholesterol
            if cat["C"] == "Normal":
                cholesterol = float(rng.uniform(120.0, 199.0))
            elif cat["C"] == "High":
                cholesterol = float(rng.uniform(240.0, 350.0))

            features = build_ml_feature_vector(
                age=age,
                gender=gender,
                pregnant=pregnant,
                glucose=glucose,
                glucose_type=glucose_type,
                haemoglobin=haemoglobin,
                cholesterol=cholesterol
            )
            rows.append(features)
            labels.append(cat["label"])
            
    return np.array(rows), np.array(labels)


def train_and_save_model(path: Path = MODEL_PATH):
    X, y = build_training_data()
    model = RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)
    model.fit(X, y)
    joblib.dump(model, path)
    return model


if __name__ == "__main__":
    train_and_save_model()
    print(f"Saved model to {MODEL_PATH}")
