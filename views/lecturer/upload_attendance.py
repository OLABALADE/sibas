from datetime import datetime

import pandas as pd
import streamlit as st

from auth.session import require_role, clear_session
from models.course import list_courses_by_lecturer
from models.attendance import (
    list_attendance_sessions, get_attendance_record,
    create_attendance_record, update_attendance_record, add_audit_log_entry,
)
from utils.csv_parser import parse_attendance_csv, CsvValidationError

require_role("Lecturer")

lecturer_id = st.session_state.get("lecturer_id", "")
username = st.session_state.get("username", "Lecturer")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("Upload Attendance")
st.caption("Upload a CSV file to record attendance for a session you own")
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

if not course_options:
    st.info("You are not assigned to any courses yet.")
    st.stop()

sel_course_label = st.selectbox("Course", list(course_options.keys()), key="up_course")
sel_course_code = course_options[sel_course_label]

try:
    sessions = list_attendance_sessions(sel_course_code)
    own_sessions = [s for s in sessions if s.get("lecturerid") == lecturer_id]
except Exception as e:
    st.error(f"Could not load sessions: {e}")
    own_sessions = []

if not own_sessions:
    st.info("You have no attendance sessions for this course yet. Start one from 'Attendance Session' first.")
    st.stop()

session_labels = {
    f"{s['sessiondate']} - Period {s['period']} ({s['starttime']})": s
    for s in own_sessions
}
sel_session_label = st.selectbox("Session", list(session_labels.keys()), key="up_session")
sel_session = session_labels[sel_session_label]

st.info(
    "CSV must have exactly **two columns**: matriculation number and status. \n"
    "Status must be either `Present` or `Absent` — any other value will be rejected. "
    "An optional header row is allowed."
)

uploaded = st.file_uploader("Upload CSV", type=["csv"], key="up_file")

if uploaded:
    try:
        records = parse_attendance_csv(uploaded)
        st.caption(f"Parsed {len(records)} valid row(s).")
        preview_df = pd.DataFrame(records, columns=["Matric Number", "Status"])
        st.dataframe(preview_df, use_container_width=True, hide_index=True)

        if st.button("Confirm and Save Attendance", type="primary", key="up_confirm"):
            now = datetime.now()
            inserted, updated, errors = 0, 0, []

            for matric, status in records:
                try:
                    existing = get_attendance_record(
                        sel_course_code, sel_session["sessiondate"], sel_session["period"], matric
                    )
                    if existing:
                        prev_status = existing.get("attendancestatus")
                        if prev_status != status:
                            update_attendance_record(
                                sel_course_code, sel_session["sessiondate"], sel_session["period"],
                                matric, status,
                            )
                            add_audit_log_entry(
                                prev_status, status, now.date(), now.time(),
                                sel_course_code, sel_session["sessiondate"], sel_session["period"],
                                matric, lecturer_id,
                            )
                            updated += 1
                    else:
                        create_attendance_record(
                            sel_course_code, sel_session["sessiondate"], sel_session["period"],
                            matric, status,
                        )
                        inserted += 1
                except Exception as row_err:
                    errors.append(f"{matric}: {row_err}")

            if errors:
                st.warning(
                    f"Saved with {len(errors)} issue(s). Inserted {inserted}, updated {updated}.\n"
                    + "\n".join(errors)
                )
            else:
                st.success(f"Attendance recorded — {inserted} inserted, {updated} updated.")

    except CsvValidationError as e:
        st.error(str(e))
    except Exception as e:
        st.error(f"Upload failed: {e}")
