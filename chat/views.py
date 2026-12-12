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


def open_chat(username):
    st.session_state.active_chat = username
    st.rerun()


def chat_screen(db):
    me = st.session_state.user
    profiles = db.list_profiles()
    active = st.session_state.get("active_chat")
    if active is not None and active not in profiles:
        del st.session_state["active_chat"]
        active = None
    with st.sidebar:
        st.markdown(f"Logged in as **{accounts_models.label(me, profiles.get(me))}**")
        st.subheader("Your chats")
        chats = services.list_chats(db, me)
        if not chats:
            st.info("No chats yet. Search for someone below to start one.")
        for username in chats:
            if st.button(
                accounts_models.label(username, profiles.get(username)),
                key=f"chat_{username}",
                type="primary" if username == active else "secondary",
            ):
                open_chat(username)
        query = st.text_input("Find someone", placeholder="Username, name or exact email", key="search_query")
        if len(query.strip()) >= settings.SEARCH_MIN_LENGTH:
            results = services.search_users(db, me, query)
            if not results:
                st.caption("No users found.")
            for username in results:
                if st.button(accounts_models.label(username, profiles.get(username)), key=f"found_{username}"):
                    open_chat(username)
        if st.button("Log out"):
            del st.session_state["user"]
            st.session_state.pop("active_chat", None)
            st.rerun()
    st.title("PhishLens Chat")
    if active is None:
        st.info("Pick a chat or search for someone to start chatting.")
        return
    st.subheader(f"Chat with {accounts_models.label(active, profiles.get(active))}")
    conversation_view(db, me, active)
    text = st.chat_input("Type a message")
    if text and text.strip():
        services.send_message(db, me, active, text)
        st.rerun()
