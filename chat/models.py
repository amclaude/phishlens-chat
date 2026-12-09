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
