"""Chat actions. No Streamlit dependency."""


def send_message(db, sender, recipient, text):
    """Store a message. Ignore empty text."""
    text = text.strip()
    if text:
        db.send_message(sender, recipient, text)


def get_conversation(db, a, b):
    """Return the messages between a and b, oldest first."""
    return db.get_conversation(a, b)


def list_users(db, me):
    """Return the other users, sorted."""
    return [u for u in db.list_users() if u != me]
