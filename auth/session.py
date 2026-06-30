from __future__ import annotations
import streamlit as st

def set_session(user: dict) -> None:
    # Case-insensitive lookup helper
    def get_val(d, key):
        for k, v in d.items():
            if k.lower() == key.lower():
                return v
        return None

    st.session_state.logged_in = True
    st.session_state.username = get_val(user, "username")
    st.session_state.role = get_val(user, "role")
    st.session_state.matric_number = get_val(user, "matricnumber")
    st.session_state.lecturer_id = get_val(user, "lecturerid")

def clear_session() -> None:
    for key in ["logged_in", "username", "role", "matric_number", "lecturer_id"]:
        st.session_state.pop(key, None)

def is_logged_in() -> bool:
    return st.session_state.get("logged_in", False)

def require_role(*roles: str) -> None:
    if not is_logged_in():
        st.error("You must be logged in.")
        st.stop()
    if st.session_state.role not in roles:
        st.error("You do not have permission to view this page.")
        st.stop()