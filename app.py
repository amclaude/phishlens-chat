"""PhishLens Chat: a small messaging demo that warns about phishing links."""
import streamlit as st

import links
from accounts.views import login_screen
from core.db import get_store
from phishing.views import show_warning

st.set_page_config(page_title="PhishLens Chat", page_icon="\U0001F6E1")

@st.fragment(run_every=3)
def conversation_view(db, me, other):
    for i, msg in enumerate(db.get_conversation(me, other)):
        role = "user" if msg["sender"] == me else "assistant"
        with st.chat_message(role):
            st.caption(msg["sender"])
            st.write(msg["text"])
            for j, url in enumerate(links.extract_urls(msg["text"])):
                if st.button(f"\U0001F517 {links.shorten_url(url)}", key=f"link_{i}_{j}"):
                    show_warning(url)


def chat_screen(db):
    me = st.session_state.user
    others = [u for u in db.list_users() if u != me]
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
        db.send_message(me, other, text.strip())
        st.rerun()


db = get_store()
if "user" in st.session_state:
    chat_screen(db)
else:
    login_screen(db)
