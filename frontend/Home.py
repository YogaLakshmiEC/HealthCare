import streamlit as st

st.set_page_config(page_title="Health Records App", layout="wide")

st.title("Health Records App")
st.write(
    "Use the pages in the sidebar to add, view, edit, and delete patient records. "
    "The backend validates data and generates the risk remark."
)

