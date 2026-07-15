from datetime import date
import pathlib
import sys

import requests
import streamlit as st

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
from utils import api, handle_response

st.title("Add Patient")

with st.form("add_patient"):
    full_name = st.text_input("Full Name")
    date_of_birth = st.date_input("Date of Birth", value=date(2000, 1, 1), max_value=date.today())
    email = st.text_input("Email Address")
    glucose = st.number_input("Glucose", min_value=0.0, step=1.0)
    haemoglobin = st.number_input("Haemoglobin", min_value=0.0, step=0.1)
    cholesterol = st.number_input("Cholesterol", min_value=0.0, step=1.0)
    submitted = st.form_submit_button("Create")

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
        response = requests.post(f"{api()}/patients", json=payload, timeout=30)
        record = handle_response(response)
        st.success(f"Created patient with risk category: {record['risk_category']}")
        st.json(record)
    except Exception as exc:
        st.error(str(exc))
