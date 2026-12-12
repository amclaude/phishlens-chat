"""Login and signup screen."""
import streamlit as st

from accounts import services
from chat.cache import cached_profiles


def submit(db, request):
    """Run the log in or sign up call. Return (tab, message) on failure, else None."""
    kind, *args = request
    if kind == "login":
        user = services.login(db, *args)
        message = "Wrong username or password."
    else:
        try:
            user = services.signup(db, *args)
        except ValueError as err:
            return kind, str(err)
        message = "That username is taken."
        if user:
            cached_profiles.clear()
    if not user:
        return kind, message
    st.session_state.user = user
    st.session_state.pop("auth_tab", None)
    return None


def login_screen(db, slot):
    # A click only stores the request. The next run swaps the form for a spinner, then does the slow call.
    request = st.session_state.pop("auth_request", None)
    error = None
    if request:
        text = "Signing in..." if request[0] == "login" else "Creating account..."
        st.session_state.auth_tab = "Log in" if request[0] == "login" else "Sign up"  # the spinner resets the tabs
        with slot, st.spinner(text):
            error = submit(db, request)
        if error is None:
            st.rerun()
    with slot.container():
        st.title("PhishLens Chat")
        tab_login, tab_signup = st.tabs(["Log in", "Sign up"], default=st.session_state.get("auth_tab"))
        with tab_login:
            username = st.text_input("Username", key="login_user")
            password = st.text_input("Password", type="password", key="login_pass")
            if st.button("Log in", key="login_btn"):
                st.session_state.auth_request = ("login", username, password)
                st.rerun()
            if error and error[0] == "login":
                st.error(error[1])
        with tab_signup:
            name = st.text_input("Name", key="signup_name", help="Shown to other users, 1-50 characters")
            email = st.text_input("Email", key="signup_email", help="Stored as a contact field. Not verified.")
            username = st.text_input("Username", key="signup_user", help="3-20 letters or digits")
            password = st.text_input("Password", type="password", key="signup_pass", help="At least 4 characters")
            if st.button("Sign up", key="signup_btn"):
                st.session_state.auth_request = ("signup", username, password, name, email)
                st.rerun()
            if error and error[0] == "signup":
                st.error(error[1])
