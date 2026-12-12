"""Message document builder. No Streamlit dependency."""
import time


def conversation_id(a, b):
    return "__".join(sorted([a, b]))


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
