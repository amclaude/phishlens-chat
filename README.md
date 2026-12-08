# PhishLens Chat

A small Streamlit messaging demo. It shows where the PhishLens phishing-URL model can be used.
When a user clicks a link in a message, a pop-up shows a risk score and warns about phishing.

This is a showcase of integration for a class defense. It is not a product.

## Architecture

1. `app.py` is the Streamlit UI: login, chat, link buttons, warning dialog.
2. `links.py` finds URLs in message text with a regex.
3. `analyzer.py` loads the model from `model/` once and scores a URL. It never fetches the URL.
4. `store.py` has one interface (`create_user`, `verify_user`, `list_users`, `send_message`, `get_conversation`) with two backends: `FirestoreStore` and `LocalStore`.
5. `auth.py` hashes passwords with `hashlib.scrypt` and a random salt.

Links are shown as buttons, not anchors. Every click goes through the model first.
The pop-up shows a score from 0 to 100, a risk level (Low, Medium, High) and plain reasons.
The user can choose "Go back" or "Open anyway".

## Run locally (no setup needed)

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

Without secrets, the app uses a local file `.local_store.json`. The sidebar and login screen show which backend is active.

## Firebase setup (Cloud Firestore)

1. Create a project in the Firebase console.
2. Open Build > Firestore Database. Create a database in production mode.
3. Open Project settings > Service accounts. Click "Generate new private key". A JSON file downloads.
4. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`. Paste the values from the JSON file into the `[firebase]` table.
5. Run `streamlit run app.py`. The caption now says "Cloud Firestore".

Never commit `.streamlit/secrets.toml`. It is in `.gitignore`.

## Data model

- `users/{username}`: `salt`, `pw_hash`, `created_at`.
- `messages/{auto-id}`: `conversation_id`, `sender`, `recipient`, `text`, `created_at`.

`conversation_id` is the two usernames sorted and joined with `__`.
The app queries with one `where('conversation_id','==',...)` and sorts by `created_at` in Python. No composite index is needed.

## Why Firestore and not Realtime Database

- Messages and users are natural documents with simple queries.
- The free tier is enough for a demo.
- Firestore has per-document security rules. This app does not use them: the Admin SDK bypasses rules. Production mode blocks direct client access.
- Realtime Database is simpler for live sync. That benefit is lost here, because Streamlit polls every 3 seconds anyway.
- Streamlit runs on the server, so the Admin SDK with a service account is used. No Firebase client JavaScript is needed.

## Tests

```
.venv/bin/python -m pytest tests -q
```

Tests use `LocalStore` and `streamlit.testing.v1.AppTest`. They need no network and no secrets.

## Limitations

- Auth is demo-grade: username and password, scrypt hash, no Firebase Auth, no rate limit, no password reset.
- The model uses the URL text only. It does not fetch the page.
- The model has residual bias. Legitimate URLs with deep paths can score Medium or High. For example, `docs.python.org` scored 97.8.
- The reasons are rule-based from the feature values. They explain the URL, not the model's internal decision.
- The app polls every 3 seconds and reads the whole conversation each time.
- `LocalStore` is for one server process only.
