"""PhishLens Chat: a small messaging demo that warns about phishing links."""
import streamlit as st

import analyzer
import links
import store

st.set_page_config(page_title="PhishLens Chat", page_icon="\U0001F6E1")

LEVEL_COLOR = {"Low": "green", "Medium": "orange", "High": "red"}


@st.cache_resource
def get_store():
    """Use Firestore when secrets have a [firebase] table, else the local JSON file."""
    try:
        service_account = st.secrets["firebase"]
    except Exception:
        return store.LocalStore()
    return store.FirestoreStore(service_account)


@st.cache_resource
def get_model():
    """Load the PhishLens model once per server process."""
    return analyzer.load_model()


@st.dialog("Link check")
def show_warning(url):
    get_model()
    result = analyzer.analyze_url(url)
    color = LEVEL_COLOR[result["level"]]
    st.markdown(f"**Risk score: {result['score']} / 100**")
    st.progress(result["score"] / 100)
    st.markdown(f"Risk level: :{color}[**{result['level']}**]")
    st.code(url, language=None)
    if result["level"] == "Low":
        st.success("This link looks fine.")
    else:
        st.warning("This link may be phishing. Be careful.")
    if result["reasons"]:
        st.markdown("**Why:**")
        for reason in result["reasons"]:
            st.markdown(f"- {reason}")
    col1, col2 = st.columns(2)
    if col1.button("Go back", use_container_width=True):
        st.rerun()
    open_url = analyzer.normalize_url(url)
    col2.link_button("Open anyway", open_url, use_container_width=True)


def login_screen(db):
    st.title("PhishLens Chat")
    st.caption(f"Storage: {db.name}")
    tab_login, tab_signup = st.tabs(["Log in", "Sign up"])
    with tab_login:
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Log in", key="login_btn"):
            if db.verify_user(username, password):
                st.session_state.user = store.normalize_username(username)
                st.rerun()
            else:
                st.error("Wrong username or password.")
    with tab_signup:
        username = st.text_input("Username", key="signup_user", help="3-20 letters or digits")
        password = st.text_input("Password", type="password", key="signup_pass", help="At least 4 characters")
        if st.button("Sign up", key="signup_btn"):
            try:
                created = db.create_user(username, password)
            except ValueError as err:
                st.error(str(err))
            else:
                if created:
                    st.session_state.user = store.normalize_username(username)
                    st.rerun()
                else:
                    st.error("That username is taken.")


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
