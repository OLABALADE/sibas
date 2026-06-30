import streamlit as st
from auth.session import require_role, clear_session
from models.user import get_all_users, get_user_by_role, create_user, delete_user, update_password
from auth.hashing import hash_password

require_role("Admin")

username = st.session_state.get("username", "Administrator")

if st.sidebar.button(":material/logout: Logout", use_container_width=True):
    clear_session()
    st.rerun()
st.sidebar.divider()
st.sidebar.info(f"Logged in as **{username}**")

st.title("User Management")
st.caption("Create, reset passwords, and delete user accounts")

tab_all, tab_create, tab_reset, tab_delete = st.tabs([
    "All Users", "Create User", "Reset Password", "Delete User"
])

with tab_all:
    role_filter = st.selectbox("Filter by role", ["All", "Admin", "Lecturer", "Student"], key="um_filter")
    try:
        if role_filter == "All":
            users = get_all_users()
        else:
            users = get_user_by_role(role_filter)

        if users:
            import pandas as pd
            df = pd.DataFrame(users)
            df = df.drop(columns=["passwordhash"], errors="ignore")
            df.columns = [c.title() for c in df.columns]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No users found.")
    except Exception as e:
        st.error(f"Could not load users: {e}")

with tab_create:
    st.subheader("Create New User")
    st.caption("New users(lecturers and students) have to be already registered in the system before creating an account for them.")
    c1, c2 = st.columns(2)
    with c1:
        new_username  = st.text_input("Username",         key="cu_username")
        new_role      = st.selectbox("Role", ["Admin", "Lecturer", "Student"], key="cu_role")
    with c2:
        new_password  = st.text_input("Password",         type="password", key="cu_password")
        new_password2 = st.text_input("Confirm Password", type="password", key="cu_password2")

    matric_id   = None
    lecturer_id = None
    if new_role == "Student":
        matric_id   = st.text_input("Matriculation Number", key="cu_matric")
    elif new_role == "Lecturer":
        lecturer_id = st.text_input("Lecturer ID",          key="cu_lid")

    if st.button("Create User", type="primary", key="cu_submit"):
        if not new_username or not new_password:
            st.error("Username and password are required.")
        elif new_password != new_password2:
            st.error("Passwords do not match.")
        elif new_role == "Student" and not matric_id:
            st.error("Matriculation number is required for student accounts.")
        elif new_role == "Lecturer" and not lecturer_id:
            st.error("Lecturer ID is required for lecturer accounts.")
        else:
            try:
                create_user(new_username, hash_password(new_password), new_role, matric_id, lecturer_id)
                st.success(f"User '{new_username}' created.")
            except Exception as e:
                st.error(f"Failed: {e}")

with tab_reset:
    st.subheader("Reset Password")
    rp_username  = st.text_input("Username",             key="rp_username")
    rp_password  = st.text_input("New Password",         type="password", key="rp_pw")
    rp_password2 = st.text_input("Confirm New Password", type="password", key="rp_pw2")

    if st.button("Reset Password", type="primary", key="rp_submit"):
        if not rp_username or not rp_password:
            st.error("All fields are required.")
        elif rp_password != rp_password2:
            st.error("Passwords do not match.")
        else:
            try:
                update_password(rp_username, hash_password(rp_password))
                st.success(f"Password updated for '{rp_username}'.")
            except Exception as e:
                st.error(f"Failed: {e}")

with tab_delete:
    st.subheader("Delete User")
    st.warning("This action is permanent and cannot be undone.", icon=":material/warning:")
    del_username = st.text_input("Username to delete", key="del_username")

    if st.button("Delete User", type="primary", key="del_submit"):
        if not del_username:
            st.error("Enter a username.")
        else:
            try:
                delete_user(del_username)
                st.success(f"User '{del_username}' deleted.")
            except Exception as e:
                st.error(f"Failed: {e}")