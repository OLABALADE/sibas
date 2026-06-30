import streamlit as st
import pandas as pd
from auth.session import require_role, clear_session
from models.student import (
    create_student, bulk_create_students,
    list_students, update_student, delete_student,
    get_student_by_matric_number,
)
from models.course import list_courses_in_department, enroll_student, list_programmes, list_departments, list_programmes_in_department, list_courses_in_programme
from db.connection import execute_many

require_role("Admin")

username = st.session_state.get("username", "Administrator")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("Student Registration")
st.caption("Register students individually or via bulk CSV upload")

REQUIRED_BULK_COLS = {"matricnumber", "fullname", "email", "level", "programmename", "departmentname", "coursecodes"}

tab_list, tab_single, tab_bulk, tab_edit = st.tabs([
    "All Students", "Register Student", "Bulk Upload", "Edit / Remove"
])

depts = {}
for d in list_departments():
    depts[d["departmentname"]] = {
        "courses": list_courses_in_department(d["departmentname"]),
        "programmes": list_programmes_in_department(d["departmentname"])
    }

with tab_list:
    try:
        students = list_students()
        if students:
            df = pd.DataFrame(students)
            df.columns = [c.title() for c in df.columns]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No students registered yet.")
    except Exception as e:
        st.error(f"Could not load students: {e}")

with tab_single:
    st.subheader("Register New Student")
    c1, c2 = st.columns(2)
    with c1:
        matric    = st.text_input("Matriculation Number", key="sr_matric")
        full_name = st.text_input("Full Name",            key="sr_name")
        email     = st.text_input("Email",                key="sr_email")
    with c2:
        level     = st.selectbox("Level", ["100", "200", "300", "400", "500"], key="sr_level")
        try:
            dept_opts = list(depts.keys())
        except Exception:
            dept_opts = []
        dept = st.selectbox("Department", dept_opts, key="sr_dept")
        try:
            progs     = depts[dept]["programmes"] if dept else []
            prog_opts = [p["programmename"] for p in progs]
        except Exception:
            prog_opts = []
        programme = st.selectbox("Programme", prog_opts, key="sr_prog")
    try:
        courses = depts[dept]["courses"] if dept else []
        course_options = {
            f"{c['coursecode']} - {c['coursetitle']}": c['coursecode']
            for c in courses
        }
    except Exception:
        course_options = {}

    selected_courses = st.multiselect(
        "Assign to Courses",
        options=list(course_options.keys()),
        key="sr_courses",
    )

    if st.button("Register Student", type="primary", key="sr_submit"):
        if not matric or not full_name or not email:
            st.error("Matric number, full name, and email are required.")
        else:
            try:
                create_student(matric, full_name, email, level, programme or None, dept or None)
                for label in selected_courses:
                    enroll_student(course_options[label], matric)
                st.success(f"{full_name} registered and enrolled in {len(selected_courses)} course(s).")
            except Exception as e:
                st.error(f"Registration failed: {e}")

with tab_bulk:
    st.subheader("Bulk CSV Upload")
    st.info(
        "CSV must have these columns: "
        "`MatricNumber, FullName, Email, Level, ProgrammeName, DepartmentName, CourseCodes`  \n"
        "`CourseCodes` should be pipe-separated e.g. `CSC301|CSC302|MAT201`"
    )

    uploaded = st.file_uploader("Upload CSV", type=["csv"], key="sr_bulk_upload")

    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            df.columns = [c.strip().lower().replace(" ", "") for c in df.columns]
            missing = REQUIRED_BULK_COLS - set(df.columns)
            if missing:
                st.error(f"Missing columns: {', '.join(missing)}")
            else:
                st.caption(f"Preview - {len(df)} rows")
                st.dataframe(df.head(5), use_container_width=True, hide_index=True)

                if st.button("Confirm and Import", type="primary", key="sr_bulk_confirm"):
                    student_rows = [
                        (
                            str(r["matricnumber"]),
                            str(r["fullname"]),
                            str(r["email"]),
                            str(r["level"]),
                            str(r["programmename"]) if r.get("programmename") else None,
                            str(r["departmentname"]) if r.get("departmentname") else None,
                        )
                        for _, r in df.iterrows()
                    ]
                    bulk_create_students(student_rows)

                    enroll_rows = []
                    for _, r in df.iterrows():
                        for code in str(r.get("coursecodes", "")).split("|"):
                            code = code.strip()
                            if code:
                                enroll_rows.append((code, str(r["matricnumber"])))

                    if enroll_rows:
                        execute_many(
                            "INSERT INTO Enroll (CourseCode, MatricNumber, eligibilityOverride) VALUES (%s, %s,False) ON CONFLICT DO NOTHING",
                            enroll_rows,
                        )

                    st.success(f"Imported {len(student_rows)} students.")
        except Exception as e:
            st.error(f"Import failed: {e}")

with tab_edit:
    st.subheader("Edit or Remove Student")
    # Strip input to avoid lookup failures due to accidental spaces
    edit_matric_raw = st.text_input("Enter Matriculation Number", key="edit_matric_lookup")
    edit_matric = edit_matric_raw.strip() if edit_matric_raw else ""

    if edit_matric:
        # if the matric changed, fetch and update session state for fields
        if st.session_state.get("_last_edit_matric") != edit_matric:
            student_data = get_student_by_matric_number(edit_matric)
            if student_data:
                # Explicitly set session state to force widget updates
                st.session_state["e_name"] = student_data.get("fullname", "")
                st.session_state["e_email"] = student_data.get("email", "")
                st.session_state["e_level"] = str(student_data.get("level", "100"))
                st.session_state["e_dept"] = student_data.get("departmentname") or ""
                st.session_state["e_prog"] = student_data.get("programmename") or ""
            else:
                # Clear fields if student not found
                for k in ["e_name", "e_email", "e_level", "e_dept", "e_prog"]:
                    st.session_state.pop(k, None)
            st.session_state["_last_edit_matric"] = edit_matric

        try:
            student = get_student_by_matric_number(edit_matric)
            if student:
                c1, c2 = st.columns(2)
                with c1:
                    st.text_input("Full Name", key="e_name")
                    st.text_input("Email",     key="e_email")
                    levels  = ["100", "200", "300", "400", "500"]
                    st.selectbox("Level", levels, key="e_level")
                with c2:
                    dept_keys = list(depts.keys())
                    st.selectbox("Department", dept_keys, key="e_dept")

                    # Get programmes for the currently selected department in state
                    current_e_dept = st.session_state.get("e_dept", "")
                    e_prog_opts = [p["programmename"] for p in depts[current_e_dept]["programmes"]] if current_e_dept in depts else []
                    st.selectbox("Programme", e_prog_opts, key="e_prog")
                
                # Get the latest values from session state for the update
                e_name = str(st.session_state.get("e_name", ""))
                e_email = str(st.session_state.get("e_email", ""))
                e_level = str(st.session_state.get("e_level", "100"))
                e_dept = st.session_state.get("e_dept")
                e_prog = st.session_state.get("e_prog")

                col_save, col_del = st.columns(2)
                with col_save:
                    if st.button("Save Changes", type="primary", key="e_save"):
                        if not e_name or not e_email:
                            st.error("Full name and email are required.")
                        else:
                            try:
                                update_student(edit_matric, e_name, e_email, e_level, e_prog or None, e_dept or None)
                                st.success("Student record updated.")
                                # Clear cache to force fresh reload on next run
                                st.session_state.pop("_last_edit_matric", None)
                                st.rerun()
                            except Exception as e:
                                st.error(f"Update failed: {e}")
                with col_del:
                    if st.button("Delete Student", key="e_delete"):
                        try:
                            delete_student(edit_matric)
                            st.success(f"Student {edit_matric} deleted.")
                            st.session_state.pop("_last_edit_matric", None)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Delete failed: {e}")
            else:
                st.warning("No student found with that matric number.")
        except Exception as e:
            st.error(f"Lookup failed: {e}")