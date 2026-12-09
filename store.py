"""User and message helpers shared by the storage backends."""
import time

from accounts import services as auth_services
from config import settings


def normalize_username(username):
    return username.strip().lower()


def conversation_id(a, b):
    return "__".join(sorted([a, b]))


def _new_user(username, password):
    if not settings.USERNAME_RE.fullmatch(username):
        raise ValueError("Username must be 3-20 letters or digits.")
    if len(password) < settings.MIN_PASSWORD_LENGTH:
        raise ValueError("Password must be at least 4 characters.")
    salt, pw_hash = auth_services.hash_password(password)
    return {"salt": salt, "pw_hash": pw_hash, "created_at": time.time()}


def _new_message(sender, recipient, text):
    return {
        "conversation_id": conversation_id(sender, recipient),
        "sender": sender,
        "recipient": recipient,
        "text": text,
        "created_at": time.time(),
    }
