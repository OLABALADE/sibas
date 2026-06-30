import streamlit as st
from auth.session import require_role

require_role("Lecturer")

st.title("Attendance Sessions")
st.caption("Initiate a new attendance session for a scheduled class")
st.divider()
st.info("Coming soon.")