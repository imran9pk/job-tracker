import streamlit as st

from auth import sign_in


def render_login_form() -> None:
    _, center, _ = st.columns([1, 1.2, 1])
    with center:
        st.markdown("<br>", unsafe_allow_html=True)
        st.title("Job Application Tracker")
        st.caption("Log in with the account created for you in Supabase Auth.")

        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)

        if submitted:
            if not email or not password:
                st.error("Enter both email and password.")
            else:
                error = sign_in(email, password)
                if error:
                    st.error(f"Login failed: {error}")
                else:
                    st.rerun()
