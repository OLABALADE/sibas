from datetime import date, datetime

import pandas as pd
import streamlit as st

from auth.session import require_role, clear_session
from models.course import list_courses_by_lecturer
from models.attendance import (
    create_attendance_session, get_attendance_session, list_attendance_sessions,
    list_session_roster, update_attendance_record, create_attendance_record, add_audit_log_entry,
)

require_role("Lecturer")

lecturer_id = st.session_state.get("lecturer_id", "")
username = st.session_state.get("username", "Lecturer")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("Attendance Sessions")
st.caption("Initiate a new attendance session, or manually correct records for a session you own")
st.divider()

if not lecturer_id:
    st.error("No lecturer record linked to this account. Contact your administrator.")
    st.stop()

try:
    courses = list_courses_by_lecturer(lecturer_id)
    course_options = {f"{c['coursecode']} - {c['coursetitle']}": c["coursecode"] for c in courses}
except Exception as e:
    st.error(f"Could not load your courses: {e}")
    course_options = {}

tab_new, tab_override = st.tabs(["Start New Session", "Manage / Override Records"])

with tab_new:
    st.subheader("Initiate Attendance Session")
    if not course_options:
        st.info("You are not assigned to any courses yet.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            sel_course_label = st.selectbox("Course", list(course_options.keys()), key="as_course")
            sel_date = st.date_input("Session Date", value=date.today(), key="as_date")
        with c2:
            sel_period = st.selectbox("Period", [1, 2, 3], key="as_period")
            sel_time = st.time_input("Start Time", value=datetime.now().time().replace(microsecond=0), key="as_time")

        if st.button("Start Session", type="primary", key="as_submit"):
            course_code = course_options[sel_course_label]
            try:
                existing = get_attendance_session(course_code, sel_date, sel_period)
                if existing:
                    st.warning("A session already exists for this course, date, and period.")
                else:
                    create_attendance_session(course_code, sel_date, sel_period, sel_time, lecturer_id)
                    st.success(
                        f"Session created for {course_code} on {sel_date} (Period {sel_period}). "
                        "Upload a CSV or use the override tab to record attendance."
                    )
            except Exception as e:
                st.error(f"Could not create session: {e}")

with tab_override:
    st.subheader("Manually Override Attendance Records")
    if not course_options:
        st.info("You are not assigned to any courses yet.")
    else:
        ov_course_label = st.selectbox("Course", list(course_options.keys()), key="ov_course")
        ov_course_code = course_options[ov_course_label]

        try:
            sessions = list_attendance_sessions(ov_course_code)
        except Exception as e:
            st.error(f"Could not load sessions: {e}")
            sessions = []

        own_sessions = [s for s in sessions if s.get("lecturerid") == lecturer_id]

        if not own_sessions:
            st.info("No sessions found for this course that you own.")
        else:
            session_labels = {
                f"{s['sessiondate']} - Period {s['period']} ({s['starttime']})": s
                for s in own_sessions
            }
            sel_session_label = st.selectbox("Session", list(session_labels.keys()), key="ov_session")
            sel_session = session_labels[sel_session_label]

            try:
                roster = list_session_roster(ov_course_code, sel_session["sessiondate"], sel_session["period"])
            except Exception as e:
                st.error(f"Could not load roster: {e}")
                roster = []

            if not roster:
                st.info("No students enrolled in this course.")
            else:
                roster_df = pd.DataFrame(roster)
                roster_df["Present"] = roster_df["attendancestatus"] == "Present"
                edit_df = roster_df[["matricnumber", "fullname", "Present"]].rename(columns={
                    "matricnumber": "Matric Number",
                    "fullname": "Full Name",
                })

                edited = st.data_editor(
                    edit_df,
                    use_container_width=True,
                    hide_index=True,
                    disabled=["Matric Number", "Full Name"],
                    key="ov_editor",
                )

                if st.button("Save Corrections", type="primary", key="ov_save"):
                    now = datetime.now()
                    changed = 0
                    errors = []
                    try:
                        for _, row in edited.iterrows():
                            matric = row["Matric Number"]
                            new_status = "Present" if row["Present"] else "Absent"
                            prev_row = roster_df.loc[roster_df["matricnumber"] == matric, "attendancestatus"]
                            prev_status = prev_row.iloc[0] if not prev_row.empty else "Absent"

                            if new_status != prev_status:
                                rows_updated = update_attendance_record(
                                    ov_course_code, sel_session["sessiondate"], sel_session["period"],
                                    matric, new_status,
                                )
                                if rows_updated == 0:
                                    create_attendance_record(
                                        ov_course_code, sel_session["sessiondate"], sel_session["period"],
                                        matric, new_status,
                                    )
                                add_audit_log_entry(
                                    prev_status, new_status, now.date(), now.time(),
                                    ov_course_code, sel_session["sessiondate"], sel_session["period"],
                                    matric, lecturer_id,
                                )
                                changed += 1
                        st.success(f"Updated {changed} record(s).")
                    except Exception as e:
                        st.error(f"Could not save corrections: {e}")
