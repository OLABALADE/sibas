import streamlit as st
from auth.session import require_role

require_role("Student")

st.title("Student Dashboard")
st.caption(f"Welcome, {st.session_state.get('username', '')}")
st.divider()
st.info("Your attendance records will appear here.")