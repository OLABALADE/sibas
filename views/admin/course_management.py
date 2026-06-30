import streamlit as st
import pandas as pd
from auth.session import require_role, clear_session
from models.course import (
    list_courses, create_course, update_course_threshold,
    list_course_lecturers, assign_lecturer_to_course,
    list_course_enrollments,list_departments
)

require_role("Admin")

username = st.session_state.get("username", "Administrator")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("Course Management")
st.caption("Manage courses, assign lecturers, and configure thresholds")

tab_list, tab_create, tab_assign, tab_enroll, tab_threshold = st.tabs([
    "All Courses", "Create Course", "Assign Lecturer", "View Enrollments", "Attendance Threshold"
])
depts = list_departments()
depts_opts = {f"{d['departmentname']}" for d in depts}

with tab_list:
    try:
        courses = list_courses()
        if courses:
            df = pd.DataFrame(courses)
            df.columns = [c.title() for c in df.columns]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No courses found.")
    except Exception as e:
        st.error(f"Could not load courses: {e}")

with tab_create:
    st.subheader("Create New Course")
    c1, c2 = st.columns(2)
    with c1:
        cc_code  = st.text_input("Course Code",  key="cc_code")
        cc_title = st.text_input("Course Title", key="cc_title")
    with c2:
        # cc_dept   = st.text_input("Department Name", key="cc_dept") 
        cc_dept = st.selectbox("Department", depts_opts, key="cc_dept")
        cc_thresh = st.number_input("Attendance Threshold (%)", min_value=0, max_value=100, value=80, key="cc_thresh")

    if st.button("Create Course", type="primary", key="cc_submit"):
        if not cc_code or not cc_title or not cc_dept:
            st.error("Course code, title and department are required.")
        else:
            try:
                create_course(cc_code, cc_title, float(cc_thresh), cc_dept)
                st.success(f"Course {cc_code} created.")
            except Exception as e:
                st.error(f"Failed: {e}")

with tab_assign:
    st.subheader("Assign Lecturer to Course")
    try:
        courses     = list_courses()
        course_opts = {f"{c['coursecode']} - {c['coursetitle']}": c['coursecode'] for c in courses}
    except Exception:
        course_opts = {}

    al_course = st.selectbox("Select Course", list(course_opts.keys()), key="al_course")
    al_lid    = st.text_input("Lecturer ID", key="al_lid")

    if al_course:
        code = course_opts[al_course]
        try:
            lecturers = list_course_lecturers(code)
            if lecturers:
                st.caption(f"Currently assigned to {code}:")
                df = pd.DataFrame(lecturers)
                df.columns = [c.title() for c in df.columns]
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.caption("No lecturers assigned yet.")
        except Exception:
            pass

    if st.button("Assign Lecturer", type="primary", key="al_submit"):
        if not al_course or not al_lid:
            st.error("Select a course and enter a lecturer ID.")
        else:
            try:
                assign_lecturer_to_course(course_opts[al_course], al_lid)
                st.success("Lecturer assigned.")
            except Exception as e:
                st.error(f"Failed: {e}")

with tab_enroll:
    st.subheader("Course Enrollments")
    try:
        courses     = list_courses()
        course_opts = {f"{c['coursecode']} - {c['coursetitle']}": c['coursecode'] for c in courses}
    except Exception:
        course_opts = {}

    ve_course = st.selectbox("Select Course", list(course_opts.keys()), key="ve_course")
    if ve_course:
        try:
            enrolled = list_course_enrollments(course_opts[ve_course])
            if enrolled:
                df = pd.DataFrame(enrolled)
                df.columns = [c.title() for c in df.columns]
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("No students enrolled in this course.")
        except Exception as e:
            st.error(f"Could not load: {e}")

with tab_threshold:
    st.subheader("Update Attendance Threshold")
    st.info("Change the minimum attendance percentage required for eligibility in a course.")
    try:
        courses     = list_courses()
        course_opts = {
            f"{c['coursecode']} - {c['coursetitle']} (currently {c['attendancethreshold']}%)": c['coursecode']
            for c in courses
        }
    except Exception:
        course_opts = {}

    th_course = st.selectbox("Select Course", list(course_opts.keys()), key="th_course")
    th_value  = st.number_input("New Threshold (%)", min_value=0, max_value=100, value=80, key="th_value")

    if st.button("Update Threshold", type="primary", key="th_submit"):
        if th_course:
            try:
                update_course_threshold(course_opts[th_course], float(th_value))
                st.success("Threshold updated.")
            except Exception as e:
                st.error(f"Failed: {e}")