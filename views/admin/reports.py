import streamlit as st
import pandas as pd
from io import StringIO
from auth.session import require_role, clear_session
from models.report import (
    system_wide_summary, department_attendance_summary,
    course_attendance_breakdown, ineligible_students,
    student_course_attendance_summary,
)
from models.course import list_courses, list_departments

require_role("Admin")

username = st.session_state.get("username", "Administrator")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("Reports")
st.caption("Generate and export attendance reports")


def to_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode()


def to_pdf(df: pd.DataFrame, title: str) -> bytes:
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from io import BytesIO

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=20, rightMargin=20, topMargin=30, bottomMargin=20)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(title, styles["Title"]))
    elements.append(Spacer(1, 12))

    col_names = [str(c) for c in df.columns]
    data = [col_names] + [[str(v) for v in row] for _, row in df.iterrows()]

    col_width = (landscape(A4)[0] - 40) / max(len(col_names), 1)
    table = Table(data, colWidths=[col_width] * len(col_names), repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, 0),  colors.HexColor("#2d55d6")),
        ("TEXTCOLOR",   (0, 0), (-1, 0),  colors.white),
        ("FONTNAME",    (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6fb")]),
        ("GRID",        (0, 0), (-1, -1), 0.4, colors.HexColor("#d0d0d0")),
        ("ALIGN",       (0, 0), (-1, -1), "LEFT"),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING",     (0, 0), (-1, -1), 5),
    ]))
    elements.append(table)
    doc.build(elements)
    return buf.getvalue()


def export_row(df: pd.DataFrame, filename_base: str, title: str) -> None:
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            ":material/download: Export CSV",
            to_csv(df),
            f"{filename_base}.csv",
            "text/csv",
            use_container_width=True,
        )
    with c2:
        try:
            st.download_button(
                ":material/picture_as_pdf: Export PDF",
                to_pdf(df, title),
                f"{filename_base}.pdf",
                "application/pdf",
                use_container_width=True,
            )
        except Exception:
            st.info("Install reportlab to enable PDF export: `pip install reportlab`")


tab_system, tab_dept, tab_course, tab_student, tab_ineligible = st.tabs([
    "System Overview", "By Department", "By Course", "By Student", "Ineligible Students"
])

with tab_system:
    st.subheader("System-wide Attendance Summary")
    try:
        data = system_wide_summary()
        if data:
            df = pd.DataFrame(data)
            df.columns = [c.replace("_", " ").title() for c in df.columns]
            st.dataframe(df, use_container_width=True, hide_index=True)
            export_row(df, "system_summary", "System-wide Attendance Summary")
        else:
            st.info("No data available yet.")
    except Exception as e:
        st.error(f"Could not load: {e}")

with tab_dept:
    st.subheader("Department Attendance Summary")
    try:
        depts     = list_departments()
        dept_opts = [d["departmentname"] for d in depts]
    except Exception:
        dept_opts = []

    sel_dept = st.selectbox("Select Department", dept_opts, key="rep_dept")
    if sel_dept:
        try:
            data = department_attendance_summary(sel_dept)
            if data:
                df = pd.DataFrame(data)
                df.columns = [c.replace("_", " ").title() for c in df.columns]
                st.dataframe(df, use_container_width=True, hide_index=True)
                export_row(df, f"{sel_dept}_summary", f"{sel_dept} Attendance Summary")
            else:
                st.info("No data for this department.")
        except Exception as e:
            st.error(f"Could not load: {e}")

with tab_course:
    st.subheader("Course Attendance Breakdown")
    try:
        courses     = list_courses()
        course_opts = {f"{c['coursecode']} - {c['coursetitle']}": c['coursecode'] for c in courses}
    except Exception:
        course_opts = {}

    sel_course = st.selectbox("Select Course", list(course_opts.keys()), key="rep_course")
    if sel_course:
        try:
            data = course_attendance_breakdown(course_opts[sel_course])
            if data:
                df = pd.DataFrame(data)
                df["is_ineligible"] = df["is_ineligible"].map({True: "Ineligible", False: "Eligible"})
                df.columns = [c.replace("_", " ").title() for c in df.columns]
                st.dataframe(df, use_container_width=True, hide_index=True)
                export_row(df, f"{course_opts[sel_course]}_breakdown", f"{sel_course} Attendance Breakdown")
            else:
                st.info("No data for this course.")
        except Exception as e:
            st.error(f"Could not load: {e}")

with tab_student:
    st.subheader("Individual Student Report")
    matric_input = st.text_input("Enter Matriculation Number", key="rep_matric")
    if matric_input:
        try:
            data = student_course_attendance_summary(matric_input)
            if data:
                df = pd.DataFrame(data)
                df["is_ineligible"] = df["is_ineligible"].map({True: "Ineligible", False: "Eligible"})
                df.columns = [c.replace("_", " ").title() for c in df.columns]
                st.dataframe(df, use_container_width=True, hide_index=True)
                export_row(df, f"{matric_input}_report", f"Attendance Report - {matric_input}")
            else:
                st.info("No records found for this student.")
        except Exception as e:
            st.error(f"Could not load: {e}")

with tab_ineligible:
    st.subheader("Ineligible Students")
    st.info("Students whose attendance is below their course threshold with no eligibility override.")
    try:
        data = ineligible_students()
        if data:
            df = pd.DataFrame(data)
            df["is_ineligible"] = df["is_ineligible"].map({True: "Ineligible", False: "Eligible"})
            df.columns = [c.replace("_", " ").title() for c in df.columns]
            st.dataframe(df, use_container_width=True, hide_index=True)
            export_row(df, "ineligible_students", "Ineligible Students Report")
        else:
            st.success("No ineligible students at this time.")
    except Exception as e:
        st.error(f"Could not load: {e}")