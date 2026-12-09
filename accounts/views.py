"""Login and signup screen."""
import streamlit as st

from accounts import services


def login_screen(db):
    st.title("PhishLens Chat")
    st.caption(f"Storage: {db.name}")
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
        username = st.text_input("Username", key="signup_user", help="3-20 letters or digits")
        password = st.text_input("Password", type="password", key="signup_pass", help="At least 4 characters")
        if st.button("Sign up", key="signup_btn"):
            try:
                user = services.signup(db, username, password)
            except ValueError as err:
                st.error(str(err))
            else:
                if user:
                    st.session_state.user = user
                    st.rerun()
                else:
                    st.error("That username is taken.")
