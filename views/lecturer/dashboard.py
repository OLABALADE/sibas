import pandas as pd
import streamlit as st

from auth.session import require_role, clear_session
from models.course import list_courses_by_lecturer
from models.attendance import list_attendance_sessions

require_role("Lecturer")

lecturer_id = st.session_state.get("lecturer_id", "")
username = st.session_state.get("username", "Lecturer")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("Lecturer Dashboard")
st.caption(f"Welcome, {username}")
st.divider()

if not lecturer_id:
    st.error("No lecturer record linked to this account. Contact your administrator.")
    st.stop()

try:
    courses = list_courses_by_lecturer(lecturer_id)
except Exception as e:
    st.error(f"Could not load your courses: {e}")
    courses = []

st.subheader("My Courses")
if courses:
    courses_df = pd.DataFrame(courses)
    courses_df.columns = [c.replace("_", " ").title() for c in courses_df.columns]
    st.dataframe(courses_df, use_container_width=True, hide_index=True)
else:
    st.info("You are not assigned to any courses yet.")

st.divider()
st.subheader("Recent Attendance Sessions")

try:
    all_sessions = []
    for c in courses:
        all_sessions.extend(list_attendance_sessions(c["coursecode"]))
except Exception as e:
    st.error(f"Could not load sessions: {e}")
    all_sessions = []

if all_sessions:
    sessions_df = pd.DataFrame(all_sessions).head(10)
    sessions_df.columns = [c.replace("_", " ").title() for c in sessions_df.columns]
    st.dataframe(sessions_df, use_container_width=True, hide_index=True)
else:
    st.info("No attendance sessions recorded yet. Start one from 'Attendance Session' in the sidebar.")

st.caption("Use **Attendance Session** to initiate a session or manually correct records, "
           "and **Upload Attendance** to bulk-enroll attendance via CSV.")
