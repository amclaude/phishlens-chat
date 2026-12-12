"""Login and signup screen."""
import streamlit as st

from accounts import services
from chat.cache import cached_profiles


def login_screen(db):
    st.title("PhishLens Chat")
    tab_login, tab_signup = st.tabs(["Log in", "Sign up"])
    with tab_login:
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Log in", key="login_btn"):
            user = services.login(db, username, password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Wrong username or password.")
    with tab_signup:
        name = st.text_input("Name", key="signup_name", help="Shown to other users, 1-50 characters")
        email = st.text_input("Email", key="signup_email", help="Stored as a contact field. Not verified.")
        username = st.text_input("Username", key="signup_user", help="3-20 letters or digits")
        password = st.text_input("Password", type="password", key="signup_pass", help="At least 4 characters")
        if st.button("Sign up", key="signup_btn"):
            try:
                user = services.signup(db, username, password, name, email)
            except ValueError as err:
                st.error(str(err))
            else:
                if user:
                    cached_profiles.clear()
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("That username is taken.")
