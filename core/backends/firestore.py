"""Cloud Firestore backend. Same interface as the local backend."""
from accounts import models, services as auth_services
from chat import models as chat_models
from config import settings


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

        username = models.normalize_username(username)
        user = auth_services.build_user(username, password)
        try:
            self.db.collection("users").document(username).create(user)
        except AlreadyExists:
            return False
        return True

    def verify_user(self, username, password):
        username = models.normalize_username(username)
        if not settings.USERNAME_RE.fullmatch(username):
            return False
        user = self.db.collection("users").document(username).get().to_dict()
        return bool(user) and auth_services.verify_password(password, user["salt"], user["pw_hash"])

    def list_users(self):
        return sorted(doc.id for doc in self.db.collection("users").list_documents())

    def send_message(self, sender, recipient, text):
        self.db.collection("messages").add(chat_models.new_message(sender, recipient, text))

    def get_conversation(self, a, b):
        from google.cloud.firestore_v1.base_query import FieldFilter

        # LIMIT: reads the whole conversation on every refresh, add paging for long chats
        query = self.db.collection("messages").where(
            filter=FieldFilter("conversation_id", "==", chat_models.conversation_id(a, b))
        )
        return sorted((d.to_dict() for d in query.stream()), key=lambda m: m["created_at"])
