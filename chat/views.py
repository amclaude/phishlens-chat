"""Conversation view and chat screen."""
import streamlit as st

from accounts import models as accounts_models
from chat import services, utils
from config import settings
from phishing.views import show_warning


@st.fragment(run_every=settings.POLL_SECONDS)
def conversation_view(db, me, other):
    profiles = db.list_profiles()
    for i, msg in enumerate(services.get_conversation(db, me, other)):
        role = "user" if msg["sender"] == me else "assistant"
        with st.chat_message(role):
            st.caption(accounts_models.label(msg["sender"], profiles.get(msg["sender"])))
            st.write(msg["text"])
            for j, url in enumerate(utils.extract_urls(msg["text"])):
                if st.button(f"\U0001F517 {utils.shorten_url(url)}", key=f"link_{i}_{j}"):
                    show_warning(url)


def chat_screen(db):
    me = st.session_state.user
    others = services.list_users(db, me)
    profiles = db.list_profiles()
    with st.sidebar:
        st.markdown(f"Logged in as **{accounts_models.label(me, profiles.get(me))}**")
        other = (
            st.selectbox(
                "Chat with",
                others,
                format_func=lambda u: accounts_models.label(u, profiles.get(u)),
            )
            if others
            else None
        )
        if st.button("Log out"):
            del st.session_state["user"]
            st.rerun()
    st.title("PhishLens Chat")
    if other is None:
        st.info("No other users yet. Sign up a second account to start chatting.")
        return
    st.subheader(f"Chat with {accounts_models.label(other, profiles.get(other))}")
    conversation_view(db, me, other)
    text = st.chat_input("Type a message")
    if text and text.strip():
        services.send_message(db, me, other, text)
        st.rerun()
