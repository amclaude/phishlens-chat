"""Users and messages. Two backends with one interface: FirestoreStore and LocalStore."""
import json
import os
import re
import threading
import time
from pathlib import Path

import auth

LOCAL_PATH = Path(__file__).parent / ".local_store.json"
# No '_' or '/', so conversation ids stay unambiguous and document paths stay valid.
USERNAME_RE = re.compile(r"[a-z0-9]{3,20}")


def normalize_username(username):
    return username.strip().lower()


def conversation_id(a, b):
    return "__".join(sorted([a, b]))


def _new_user(username, password):
    if not USERNAME_RE.fullmatch(username):
        raise ValueError("Username must be 3-20 letters or digits.")
    if len(password) < 4:
        raise ValueError("Password must be at least 4 characters.")
    salt, pw_hash = auth.hash_password(password)
    return {"salt": salt, "pw_hash": pw_hash, "created_at": time.time()}


def _new_message(sender, recipient, text):
    return {
        "conversation_id": conversation_id(sender, recipient),
        "sender": sender,
        "recipient": recipient,
        "text": text,
        "created_at": time.time(),
    }


class LocalStore:
    name = "Local JSON file"
    # LIMIT: lock covers one process only, use Firestore for more than one server
    _lock = threading.Lock()

    def __init__(self, path=LOCAL_PATH):
        self.path = Path(path)

    def _read(self):
        if not self.path.exists():
            return {"users": {}, "messages": []}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data):
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps(data), encoding="utf-8")
        os.replace(tmp, self.path)

    def create_user(self, username, password):
        """Return False if the username is taken. Raise ValueError on bad input."""
        username = normalize_username(username)
        user = _new_user(username, password)
        with self._lock:
            data = self._read()
            if username in data["users"]:
                return False
            data["users"][username] = user
            self._write(data)
        return True

    def verify_user(self, username, password):
        user = self._read()["users"].get(normalize_username(username))
        return bool(user) and auth.verify_password(password, user["salt"], user["pw_hash"])

    def list_users(self):
        return sorted(self._read()["users"])

    def send_message(self, sender, recipient, text):
        with self._lock:
            data = self._read()
            data["messages"].append(_new_message(sender, recipient, text))
            self._write(data)

    def get_conversation(self, a, b):
        cid = conversation_id(a, b)
        found = [m for m in self._read()["messages"] if m["conversation_id"] == cid]
        return sorted(found, key=lambda m: m["created_at"])


class FirestoreStore:
    name = "Cloud Firestore"

    def __init__(self, service_account):
        import firebase_admin
        from firebase_admin import credentials, firestore

        try:
            app = firebase_admin.get_app()
        except ValueError:
            app = firebase_admin.initialize_app(credentials.Certificate(dict(service_account)))
        self.db = firestore.client(app)

    def create_user(self, username, password):
        """Return False if the username is taken. Raise ValueError on bad input."""
        from google.api_core.exceptions import AlreadyExists

        username = normalize_username(username)
        user = _new_user(username, password)
        try:
            self.db.collection("users").document(username).create(user)
        except AlreadyExists:
            return False
        return True

    def verify_user(self, username, password):
        username = normalize_username(username)
        if not USERNAME_RE.fullmatch(username):
            return False
        user = self.db.collection("users").document(username).get().to_dict()
        return bool(user) and auth.verify_password(password, user["salt"], user["pw_hash"])

    def list_users(self):
        return sorted(doc.id for doc in self.db.collection("users").list_documents())

    def send_message(self, sender, recipient, text):
        self.db.collection("messages").add(_new_message(sender, recipient, text))

    def get_conversation(self, a, b):
        from google.cloud.firestore_v1.base_query import FieldFilter

        # LIMIT: reads the whole conversation on every refresh, add paging for long chats
        query = self.db.collection("messages").where(
            filter=FieldFilter("conversation_id", "==", conversation_id(a, b))
        )
        return sorted((d.to_dict() for d in query.stream()), key=lambda m: m["created_at"])
