"""Link warning dialog."""
import streamlit as st

from phishing import services

LEVEL_COLOR = {"Low": "green", "Medium": "orange", "High": "red"}


@st.cache_resource
def get_model():
    """Load the PhishLens model once per server process."""
    return services.load_model()


@st.dialog("Link check")
def show_warning(url):
    with st.spinner("Checking link..."):
        get_model()
        result = services.analyze_url(url)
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
    open_url = services.normalize_url(url)
    col2.link_button("Open anyway", open_url, use_container_width=True)
