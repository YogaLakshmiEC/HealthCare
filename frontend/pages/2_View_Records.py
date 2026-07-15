import pathlib
import sys

import pandas as pd
import requests
import streamlit as st

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1]))
from utils import api

st.title("View and Search Records")

query = st.text_input("Search by name or email")
sort_by = st.selectbox("Sort by", ["id", "full_name", "email", "risk_category"])
sort_order = st.selectbox("Sort order", ["asc", "desc"])

params = {"q": query or None, "sort_by": sort_by, "sort_order": sort_order}
response = requests.get(f"{api()}/patients", params=params, timeout=30)

if response.ok:
    rows = response.json()
    st.dataframe(pd.DataFrame(rows), use_container_width=True)
else:
    st.error(response.text)
