"""Conversation view and chat screen."""
import streamlit as st

from chat import services, utils
from config import settings
from phishing.views import show_warning


@st.fragment(run_every=settings.POLL_SECONDS)
def conversation_view(db, me, other):
    for i, msg in enumerate(services.get_conversation(db, me, other)):
        role = "user" if msg["sender"] == me else "assistant"
        with st.chat_message(role):
            st.caption(msg["sender"])
            st.write(msg["text"])
            for j, url in enumerate(utils.extract_urls(msg["text"])):
                if st.button(f"\U0001F517 {utils.shorten_url(url)}", key=f"link_{i}_{j}"):
                    show_warning(url)


def chat_screen(db):
    me = st.session_state.user
    others = services.list_users(db, me)
    with st.sidebar:
        st.markdown(f"Logged in as **{me}**")
        st.caption(f"Storage: {db.name}")
        other = st.selectbox("Chat with", others) if others else None
        if st.button("Log out"):
            del st.session_state["user"]
            st.rerun()
    st.title("PhishLens Chat")
    if other is None:
        st.info("No other users yet. Sign up a second account to start chatting.")
        return
    st.subheader(f"Chat with {other}")
    conversation_view(db, me, other)
    text = st.chat_input("Type a message")
    if text and text.strip():
        services.send_message(db, me, other, text)
        st.rerun()
