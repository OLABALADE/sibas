import streamlit as st


def main() -> None:
    st.set_page_config(
        page_title="SIBAS",
        page_icon="images/sibas_logo.png",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    if not st.session_state.get("logged_in", False):
        from views.login import render_login_page
        render_login_page()
        return

    role = st.session_state.get("role", "")

    if role == "Admin":
        admin_dashboard      = st.Page("views/admin/dashboard.py",            title="Dashboard",            icon=":material/dashboard:")
        user_management      = st.Page("views/admin/user_management.py",      title="User Management",      icon=":material/manage_accounts:")
        student_registration = st.Page("views/admin/student_registration.py", title="Student Registration", icon=":material/school:")
        course_management    = st.Page("views/admin/course_management.py",    title="Course Management",    icon=":material/menu_book:")
        reports              = st.Page("views/admin/reports.py",              title="Reports",              icon=":material/bar_chart:")

        st.logo("images/sibas_logo.png", icon_image="images/sibas_logo.png")

        pg = st.navigation({
            "Admin": [admin_dashboard, user_management, student_registration, course_management, reports]
        })
        pg.run()

    elif role == "Lecturer":
        lecturer_dashboard  = st.Page("views/lecturer/dashboard.py",          title="Dashboard",            icon=":material/dashboard:")
        attendance_session  = st.Page("views/lecturer/attendance_session.py", title="Attendance Session",   icon=":material/fact_check:")
        attendance_upload   = st.Page("views/lecturer/upload_attendance.py",  title="Upload Attendance",    icon=":material/upload_file:")

        st.logo("images/sibas_logo.png", icon_image="images/sibas_logo.png")

        pg = st.navigation({
            "Lecturer": [lecturer_dashboard, attendance_session, attendance_upload]
        })
        pg.run()

    elif role == "Student":
        student_dashboard = st.Page("views/student/dashboard.py", title="My Dashboard", icon=":material/person:")

        st.logo("images/sibas_logo.png", icon_image="images/sibas_logo.png")

        pg = st.navigation({
            "Student": [student_dashboard]
        })
        pg.run()

    else:
        st.error("Unknown role. Please log in again.")
        if st.button("Back to Login"):
            st.session_state.clear()
            st.rerun()


if __name__ == "__main__":
    main()