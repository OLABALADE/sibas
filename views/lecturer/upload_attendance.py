import streamlit as st
from auth.session import require_role

require_role("Lecturer")

st.title("Upload Attendance")
st.caption("Upload a CSV file to record attendance for a session")
st.divider()
st.info("Coming soon.")