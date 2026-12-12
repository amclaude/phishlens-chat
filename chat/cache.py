"""Short-lived caches for slow reads. Kept out of core, services and models."""
import streamlit as st

from chat import services


@st.cache_data(ttl=30)
def cached_profiles(_db):
    return _db.list_profiles()


@st.cache_data(ttl=3)
def cached_chats(_db, me):
    return services.list_chats(_db, me)
