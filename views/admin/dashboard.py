import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from auth.session import require_role, clear_session
from db.connection import fetch_one, fetch_all


def get_stats() -> dict:
    students  = fetch_one("SELECT COUNT(*) AS n FROM Student") or {}
    lecturers = fetch_one("SELECT COUNT(*) AS n FROM Lecturer") or {}
    courses   = fetch_one("SELECT COUNT(*) AS n FROM Course") or {}
    sessions  = fetch_one("SELECT COUNT(*) AS n FROM AttendanceSession") or {}
    return {
        "students":  students.get("n", 0),
        "lecturers": lecturers.get("n", 0),
        "courses":   courses.get("n", 0),
        "sessions":  sessions.get("n", 0),
    }


def get_recent_activity(limit: int = 10) -> list:
    return fetch_all(
        """
        SELECT
            al.AuditID,
            al.MatricNumber,
            al.CourseCode,
            al.PreviousStatus,
            al.NewStatus,
            al.ModificationDate,
            al.ModificationTime,
            l.FullName AS LecturerName
        FROM AuditLog al
        LEFT JOIN Lecturer l ON l.LecturerID = al.LecturerID
        ORDER BY al.ModificationDate DESC, al.ModificationTime DESC, al.AuditID DESC
        LIMIT %s
        """,
        (limit,),
    )


def get_attendance_overview() -> dict:
    row = fetch_one(
        """
        SELECT
            COUNT(*) FILTER (WHERE AttendanceStatus = 'Present') AS present_count,
            COUNT(*) AS total_count
        FROM AttendanceRecord
        """
    ) or {}
    total   = row.get("total_count", 0) or 0
    present = row.get("present_count", 0) or 0
    absent  = total - present
    pct     = round(present / total * 100, 1) if total > 0 else 0
    return {"present": present, "absent": absent, "total": total, "pct": pct}


require_role("Admin")

username = st.session_state.get("username", "Administrator")
st.title("Dashboard")
st.caption(f"Welcome, **{username}**")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()

st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

# metric cards
st.subheader("Overview")
try:
    stats = get_stats()
except Exception as e:
    st.error(f"Could not load stats: {e}")
    stats = {"students": "N/A", "lecturers": "N/A", "courses": "N/A", "sessions": "N/A"}

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Students",      stats["students"])
c2.metric("Total Lecturers",     stats["lecturers"])
c3.metric("Total Courses",       stats["courses"])
c4.metric("Attendance Sessions", stats["sessions"])

st.divider()

left_col, right_col = st.columns([1.3, 0.7])

with left_col:
    st.subheader("Recent Activities")
    try:
        activity = get_recent_activity()
        if activity:
            df = pd.DataFrame(activity)
            df = df.rename(columns={
                "auditid":          "ID",
                "matricnumber":     "Matric No.",
                "coursecode":       "Course",
                "previousstatus":   "Previous",
                "newstatus":        "New Status",
                "modificationdate": "Date",
                "modificationtime": "Time",
                "lecturername":     "Lecturer",
            })
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No audit activity recorded yet.")
    except Exception as e:
        st.error(f"Could not load activity: {e}")

with right_col:
    st.subheader("Attendance Overview")
    try:
        ov = get_attendance_overview()
        if ov["total"] > 0:
            fig = go.Figure(go.Pie(
                values=[ov["present"], ov["absent"]],
                labels=["Present", "Absent"],
                hole=0.6,
                marker_colors=["#2d55d6", "#d0d9f5"],
                textinfo="percent",
            ))
            fig.update_layout(
                showlegend=True,
                margin=dict(t=20, b=20, l=20, r=20),
                height=280,
                annotations=[dict(
                    text=f"{ov['pct']}%",
                    x=0.5, y=0.5,
                    font_size=22,
                    font_color="#1a1a1a",
                    showarrow=False,
                )],
            )
            st.plotly_chart(fig, use_container_width=True)
            c1, c2 = st.columns(2)
            c1.metric("Present", ov["present"])
            c2.metric("Absent",  ov["absent"])
        else:
            st.info("No attendance records yet.")
    except Exception as e:
        st.error(f"Could not load chart: {e}")