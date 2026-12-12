"""Message document builder. No Streamlit dependency."""
import time
import uuid

from config import settings


def conversation_id(a, b):
    return "__".join(sorted([a, b]))


def chat_uuid(a, b):
    """Return the URL id of the chat between a and b. Same value in both directions."""
    return str(uuid.uuid5(settings.CHAT_URL_NAMESPACE, conversation_id(a, b)))


def partner_for_uuid(value, me, usernames):
    """Return the user whose chat with me has this URL id, else None."""
    return next((u for u in usernames if u != me and chat_uuid(me, u) == value), None)


def new_message(sender, recipient, text):
    """Return the message document stored under messages/{auto-id}."""
    return {
        "conversation_id": conversation_id(sender, recipient),
        "sender": sender,
        "recipient": recipient,
        "text": text,
        "created_at": time.time(),
    }


def partners(me, messages):
    """Return who me has messages with, newest conversation first."""
    latest = {}
    for m in messages:
        if me in (m["sender"], m["recipient"]):
            other = m["recipient"] if m["sender"] == me else m["sender"]
            latest[other] = max(latest.get(other, 0), m["created_at"])
    return sorted(latest, key=latest.get, reverse=True)
