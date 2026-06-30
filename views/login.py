import streamlit as st
import base64
from pathlib import Path


def load_image_base64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def render_login_page() -> None:
    st.set_page_config(page_title="SIBAS - Login", layout="wide", initial_sidebar_state="collapsed")

    st.markdown("""
    <style>
    [data-testid="stSidebar"] { display: none; }
    [data-testid="collapsedControl"] { display: none; }
    </style>
    """, unsafe_allow_html=True)
    left_col, mid_col, right_col = st.columns([1, 1.2, 1])

    with mid_col:
        logo_path = Path("images/sibas_logo.png")
        if logo_path.exists():
            st.image(str(logo_path), width=80)
        
        st.title("SIBAS")
        st.caption("Student Information and Biometric Attendance System")
        st.divider()

        st.subheader("Welcome Back!")
        st.caption("Please sign in to your account")

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        if "login_error" not in st.session_state:
            st.session_state.login_error = ""

        if st.session_state.login_error:
            st.error(st.session_state.login_error)

        username = st.text_input(
            "Username",
            placeholder="Enter your username",
            key="login_username",
        )
        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="password",
            key="login_password",
        )

        st.markdown("<div style='height:0.3rem'></div>", unsafe_allow_html=True)

        if st.button("Login", type="primary", use_container_width=True):
            if not username or not password:
                st.session_state.login_error = "Please enter both username and password."
                st.rerun()
            else:
                try:
                    from auth.auth import login
                    from auth.session import set_session
                    user = login(username, password)
                    if user is None:
                        st.session_state.login_error = "Invalid username or password."
                        st.rerun()
                    else:
                        st.session_state.login_error = ""
                        set_session(user)
                        st.rerun()
                except Exception as e:
                    st.session_state.login_error = f"Connection error: {e}"
                    st.rerun()

        st.divider()
        st.caption("Or sign in directly as:")
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button(":material/admin_panel_settings: Admin", use_container_width=True):
                st.session_state.login_username = "admin"
                st.rerun()
        with c2:
            if st.button(":material/school: Lecturer", use_container_width=True):
                st.session_state.login_username = "lecturer"
                st.rerun()
        with c3:
            if st.button(":material/person: Student", use_container_width=True):
                st.session_state.login_username = "student"
                st.rerun()