# PhishLens Chat

A small Streamlit messaging demo. It shows where the PhishLens phishing-URL model can be used.
When a user clicks a link in a message, a pop-up shows a risk score and warns about phishing.

This is a showcase of integration for a class defense. It is not a product.

Each chat has its own URL, `?chat=<uuid>`. A reload still asks for login, then opens that chat.

## Architecture

1. `app.py` sets up the page and picks the login screen or the chat screen.
2. `chat/utils.py` finds URLs in message text with a regex.
3. `phishing/services.py` loads the model from `phishing/artifacts/` once and scores a URL. It never fetches the URL.
4. `core/backends/` has two backends with one interface (`create_user`, `verify_user`, `list_users`, `list_profiles`, `search_users`, `list_conversations`, `send_message`, `get_conversation`): `FirestoreStore` and `LocalStore`. `core/db.py` picks one.
5. `accounts/services.py` hashes passwords with `hashlib.scrypt` and a random salt.

## Project structure

```
phishlens-chat/
  app.py              entry point
  config/settings.py  constants
  core/               db.py, backends/, tests/
  accounts/           models.py, services.py, views.py, tests/
  chat/               models.py, services.py, utils.py, views.py, tests/
  phishing/           services.py, reasons.py, views.py, artifacts/, tests/
  tests/test_app.py   whole-app smoke test
  pytest.ini
```

The layout follows the Django idea. It does not use Django.

- `config/` is like `settings.py`.
- `app.py` is like `urls.py` and `wsgi.py`.
- Each app has models, services, views and tests.
- Views call services. Only `views.py`, `core/db.py` and `app.py` import Streamlit.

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
5. Run `streamlit run app.py`.

Never commit `.streamlit/secrets.toml`. It is in `.gitignore`.

## Using the chat

- The sidebar shows who is logged in, then **Find someone**, then **Your chats**, then Log out.
- **Find someone** searches by username, name or exact email. Type at least 2 characters. Results use the same list rows as chats.
- **Your chats** lists the newest conversation first. Click a row to open it. The open chat is highlighted.
- The other person's messages show a round initials avatar on the left, outside a grey bubble. The colour comes from the username. Names are not shown in bubbles.
- Your messages appear on the right in a tinted bubble with no avatar and no name.
- Email search is exact-match only, and the app never shows emails.

### Performance notes

- Profiles are cached for 30 seconds. The cache clears after a signup.
- The chat list is cached for about 3 seconds. The cache clears after you send a message.
- The phishing model loads in a background thread when the server starts. Sign in never waits for it. A link click during loading waits for that load.
- The app shows no loading text. Slow reads run without a status message.
- The conversation refreshes every 3 seconds and reads only the messages.

## Data model

- `users/{username}`: `name`, `email`, `salt`, `pw_hash`, `created_at`. Old users have no `name` or `email`. The app shows their username.
- `messages/{auto-id}`: `conversation_id`, `sender`, `recipient`, `text`, `created_at`.

`conversation_id` is the two usernames sorted and joined with `__`.
The app queries with one `where('conversation_id','==',...)` and sorts by `created_at` in Python. No composite index is needed.

## Why Firestore and not Realtime Database

- Messages and users are natural documents with simple queries.
- The free tier is enough for a demo.
- Firestore has per-document security rules. This app does not use them: the Admin SDK bypasses rules. Production mode blocks direct client access.
- Realtime Database is simpler for live sync. That benefit is lost here, because Streamlit polls every 3 seconds anyway.
- Streamlit runs on the server, so the Admin SDK with a service account is used. No Firebase client JavaScript is needed.

## Accounts

Firebase Auth is not used. The Admin SDK cannot verify passwords. Sign-in needs the Web API key plus REST or browser JS, which Streamlit does not use. It would also need email verification and reset, so moving to Firebase Auth is the next step for a real product.
Email is only a stored contact field. The app sends and verifies nothing.

## Tests

```
.venv/bin/python -m pytest -q
```

`pytest.ini` sets the test folders (each app's `tests/` plus `tests/`) and puts the project root on the import path.
Tests use `LocalStore` and `streamlit.testing.v1.AppTest`. They need no network and no secrets.

## Limitations

- Auth is demo-grade: username and password, scrypt hash, no Firebase Auth, no rate limit, no password reset.
- The model uses the URL text only. It does not fetch the page.
- The model has residual bias. Legitimate URLs with deep paths can score Medium or High. For example, `docs.python.org` scored 97.8.
- The reasons are rule-based from the feature values. They explain the URL, not the model's internal decision.
- The app polls every 3 seconds and reads the whole conversation each time.
- `LocalStore` is for one server process only.
