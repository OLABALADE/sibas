import pandas as pd
import streamlit as st

from auth.session import require_role, clear_session
from models.report import student_course_attendance_summary, student_profile_report
from utils.export import export_buttons

require_role("Student")

matric_number = st.session_state.get("matric_number", "")
username = st.session_state.get("username", "Student")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("My Dashboard")
st.caption("Your profile and attendance records")
st.divider()

if not matric_number:
    st.error("No matriculation number linked to this account. Contact your administrator.")
    st.stop()

try:
    profile = student_profile_report(matric_number)
except Exception as e:
    st.error(f"Could not load profile: {e}")
    profile = None

if profile:
    st.subheader("Profile")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Matriculation Number", profile.get("matricnumber", "—"))
        st.metric("Full Name", profile.get("fullname", "—"))
    with c2:
        st.metric("Email", profile.get("email", "—"))
        st.metric("Level", profile.get("level", "—"))
    with c3:
        st.metric("Programme", profile.get("programmename", "—") or "—")
        st.metric("Department", profile.get("departmentname", "—") or "—")
else:
    st.warning("No profile record found for your account.")

st.divider()
st.subheader("Attendance Records")

try:
    records = student_course_attendance_summary(matric_number)
except Exception as e:
    st.error(f"Could not load attendance records: {e}")
    records = []

if records:
    df = pd.DataFrame(records)

    # Summary cards
    avg_pct = df["attendance_percentage"].astype(float).mean()
    ineligible_count = int(df["is_ineligible"].sum())
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("Courses Enrolled", len(df))
    sc2.metric("Average Attendance", f"{avg_pct:.1f}%")
    sc3.metric("Courses Below Threshold", ineligible_count)

    display_df = df.copy()
    display_df["is_ineligible"] = display_df["is_ineligible"].map(
        {True: "Ineligible", False: "Eligible"}
    )
    display_df = display_df.rename(columns={
        "coursecode": "Course Code",
        "coursetitle": "Course Title",
        "total_sessions": "Total Sessions",
        "sessions_present": "Sessions Present",
        "attendance_percentage": "Attendance %",
        "attendancethreshold": "Threshold %",
        "is_ineligible": "Status",
    })

    def highlight_ineligible(row):
        color = "background-color: #fdecea" if row["Status"] == "Ineligible" else ""
        return [color] * len(row)

    st.dataframe(
        display_df.style.apply(highlight_ineligible, axis=1),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    export_buttons(display_df, f"{matric_number}_attendance", "My Attendance Report", key_prefix="student_export")
else:
    st.info("You are not enrolled in any courses with attendance records yet.")
