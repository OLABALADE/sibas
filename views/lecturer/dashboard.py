import streamlit as st
from auth.session import require_role

require_role("Lecturer")

st.title("Lecturer Dashboard")
st.caption(f"Welcome, {st.session_state.get('username', '')}")
st.divider()
st.info("Attendance session and upload pages are available in the sidebar.")