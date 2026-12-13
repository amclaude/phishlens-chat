"""Conversation view and chat screen."""
import streamlit as st

from accounts import models as accounts_models
from chat import models, services, utils
from chat.cache import cached_chats, cached_profiles
from config import settings
from phishing.views import show_warning

LIST_CSS = """
<style>
.st-key-chat-list button, .st-key-found-list button {
    justify-content: flex-start;
    text-align: left;
    border: none;
}
.st-key-chat-list button div, .st-key-found-list button div {
    justify-content: flex-start;
}
.st-key-chat-list button p, .st-key-found-list button p {
    text-align: left;
}
.st-key-chat-list button[data-testid="stBaseButton-primary"],
.st-key-found-list button[data-testid="stBaseButton-primary"] {
    background: rgba(128, 128, 128, 0.22);
    color: inherit;
    font-weight: 600;
}
[class*="st-key-msg_"][class*="_mine"] {
    background: rgba(255, 75, 75, 0.15);
    border-radius: 1rem 1rem 0.25rem 1rem;
    width: fit-content;
    max-width: 75%;
    padding: 0.75rem 1rem;
    margin-left: auto;
    text-align: right;
    color: inherit;
}
[class*="st-key-msg_"][class*="_theirs"] [data-testid="stChatMessage"] {
    background: transparent;
    padding: 0;
    margin-right: auto;
    align-items: flex-end;
}
[class*="st-key-msg_"][class*="_theirs"] [data-testid="stChatMessageContent"] {
    background: rgba(128, 128, 128, 0.15);
    border-radius: 1rem 1rem 1rem 0.25rem;
    flex: 0 1 auto;
    margin: 0;
    width: fit-content;
    max-width: 75%;
    padding: 0.75rem 1rem;
    color: inherit;
}
[class*="st-key-msg_"][class*="_mine"] [class*="st-key-link_"] {
    align-self: flex-end;
    margin-left: auto;
}
[class*="st-key-msg_"][class*="_mine"] [class*="st-key-link_"] .stButton {
    display: flex;
    justify-content: flex-end;
}
</style>
"""


def show_message(text, i):
    st.markdown(utils.safe_text(text))
    for j, url in enumerate(utils.extract_urls(text)):
        if st.button(f"\U0001F517 {utils.shorten_url(url)}", key=f"link_{i}_{j}"):
            show_warning(url)


@st.fragment(run_every=settings.POLL_SECONDS)
def conversation_view(db, me, other, profiles):
    for i, msg in enumerate(services.get_conversation(db, me, other)):
        sender = msg["sender"]
        with st.container(key=f"msg_{i}_{utils.side_for(sender, me)}"):
            if sender == me:
                show_message(msg["text"], i)
            else:
                with st.chat_message(sender, avatar=utils.avatar_for(sender, profiles.get(sender))):
                    show_message(msg["text"], i)


def open_chat(me, username):
    st.session_state.active_chat = username
    st.query_params["chat"] = models.chat_uuid(me, username)


def log_out():
    del st.session_state["user"]
    st.session_state.pop("active_chat", None)
    st.query_params.clear()


def person_row(me, username, profiles, active, prefix):
    st.button(
        accounts_models.label(username, profiles.get(username)),
        key=f"{prefix}_{username}",
        icon=":material/person:",
        type="primary" if username == active else "tertiary",
        width="stretch",
        on_click=open_chat,
        args=(me, username),
    )


def chat_screen(db):
    me = st.session_state.user
    # Draw the fixed parts first, so they show before the slower reads below.
    st.markdown(LIST_CSS, unsafe_allow_html=True)
    with st.sidebar:
        who = st.empty()
        who.markdown(f"Logged in as **{me}**")
        query = st.text_input("Find someone", placeholder="Username, name or exact email", key="search_query")
    profiles = cached_profiles(db)
    who.markdown(f"Logged in as **{utils.safe_text(accounts_models.label(me, profiles.get(me)))}**")
    wanted = st.query_params.get("chat")
    if wanted is not None:
        # Clicks set the URL and active_chat together, so the URL is never stale here.
        partner = models.partner_for_uuid(wanted, me, profiles)
        if partner is None:
            # The cache can be older than a new account, so read again before rejecting the link.
            cached_profiles.clear()
            profiles = cached_profiles(db)
            partner = models.partner_for_uuid(wanted, me, profiles)
        if partner is None:
            del st.query_params["chat"]
            st.session_state.pop("active_chat", None)
        else:
            st.session_state.active_chat = partner
    active = st.session_state.get("active_chat")
    if active is not None and active not in profiles:
        # The cache can be older than a new account, so read again before dropping the chat.
        cached_profiles.clear()
        profiles = cached_profiles(db)
    if active is not None and active not in profiles:
        del st.session_state["active_chat"]
        st.query_params.pop("chat", None)
        active = None
    # Read the message box first, so the sidebar list below already sees a new chat.
    text = st.chat_input("Type a message") if active is not None else None
    if text and text.strip():
        services.send_message(db, me, active, text)
        cached_chats.clear()
    with st.sidebar:
        if len(query.strip()) >= settings.SEARCH_MIN_LENGTH:
            results = services.search_users(db, me, query)
            with st.container(key="found-list"):
                if not results:
                    st.caption("No users found.")
                for username in results:
                    person_row(me, username, profiles, active, "found")
        st.subheader("Your chats")
        chats = cached_chats(db, me)
        if not chats:
            st.info("No chats yet. Search for someone above to start one.")
        with st.container(key="chat-list"):
            for username in chats:
                person_row(me, username, profiles, active, "chat")
        st.button("Log out", on_click=log_out)
    if active is None:
        st.info("Pick a chat or search for someone to start chatting.")
        return
    st.subheader(f"Chat with {utils.safe_text(accounts_models.label(active, profiles.get(active)))}")
    conversation_view(db, me, active, profiles)
