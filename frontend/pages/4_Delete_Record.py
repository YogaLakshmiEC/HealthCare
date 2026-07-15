import pathlib
import sys

import requests
import streamlit as st

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
from utils import api, handle_response

st.title("Delete Record")

patient_id = st.number_input("Patient ID", min_value=1, step=1)
if st.button("Delete"):
    try:
        response = requests.delete(f"{api()}/patients/{int(patient_id)}", timeout=30)
        handle_response(response)
        st.success("Deleted patient record")
    except Exception as exc:
        st.error(str(exc))
