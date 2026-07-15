from datetime import date
import pathlib
import sys

import requests
import streamlit as st

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
from utils import api, handle_response

st.title("Edit Record")

patient_id = st.number_input("Patient ID", min_value=1, step=1)
if st.button("Load"):
    response = requests.get(f"{api()}/patients/{int(patient_id)}", timeout=30)
    try:
        st.session_state["record"] = handle_response(response)
    except Exception as exc:
        st.error(str(exc))

record = st.session_state.get("record")
if record:
    with st.form("edit_patient"):
        full_name = st.text_input("Full Name", value=record["full_name"])
        date_of_birth = st.date_input("Date of Birth", value=date.fromisoformat(record["date_of_birth"]))
        email = st.text_input("Email Address", value=record["email"])
        glucose = st.number_input("Glucose", value=float(record["glucose"]), min_value=0.0, step=1.0)
        haemoglobin = st.number_input("Haemoglobin", value=float(record["haemoglobin"]), min_value=0.0, step=0.1)
        cholesterol = st.number_input("Cholesterol", value=float(record["cholesterol"]), min_value=0.0, step=1.0)
        submitted = st.form_submit_button("Update")
    if submitted:
        payload = {
            "full_name": full_name,
            "date_of_birth": date_of_birth.isoformat(),
            "email": email,
            "glucose": glucose,
            "haemoglobin": haemoglobin,
            "cholesterol": cholesterol,
        }
        try:
            response = requests.put(f"{api()}/patients/{int(patient_id)}", json=payload, timeout=30)
            updated = handle_response(response)
            st.success(f"Updated patient. New risk category: {updated['risk_category']}")
            st.json(updated)
        except Exception as exc:
            st.error(str(exc))
