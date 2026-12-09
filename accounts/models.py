"""User document builder. No Streamlit dependency."""
import time


def normalize_username(username):
    return username.strip().lower()


def new_user(salt, pw_hash):
    """Return the user document stored under users/{username}."""
    return {"salt": salt, "pw_hash": pw_hash, "created_at": time.time()}
