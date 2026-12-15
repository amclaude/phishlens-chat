# PhishLens Chat

A small Streamlit messaging demo. It shows where the PhishLens phishing-URL model can be used.
When a user clicks a suspicious link in a message, a pop-up shows a risk score and warns about phishing. Links rated Low open directly, with no pop-up.

This is a showcase for a class defense. It is not a product.

## What PhishLens is

PhishLens is a URL-only phishing detector. It comes from the CST 9/L Machine Learning project (University of Mindanao, December 2026). It reads only the text of a URL. It never opens the page.

The project is meant for a desktop analyzer. That desktop app is not built in this repository. This chat app shows one more place where the same model can be used: a messenger that checks a link before the user opens it.

The model was trained in a notebook (Google Colab, fixed random seed 42). This repository only loads the exported model. It does not train anything.

## The model

**Deployed model.** The app uses **Config D**. Config C was the earlier model (see the comparison below). Config D replaced it after a check showed that Config C flagged too many real websites.

**Data.** Two datasets are combined:

- The PhiUSIIL Phishing URL dataset (UCI id 967): 235,795 labeled URLs. After cleaning, 235,370 remained.
- The Sahingoz et al. (2019) phishing URL dataset: 54,763 URLs after cleaning. Its real URLs have subdomains and paths. PhiUSIIL's real URLs almost never do.

Together that is 290,133 URLs. 4,279 rows were removed because their domain is in an outside test set (3,125 from the second dataset, 1,154 from PhiUSIIL). The final data has 285,854 URLs. The split is 182,946 train, 45,737 validation and 57,171 test rows. The label is set so that 1 means phishing. The dataset's ready-made columns were not used. The model computes all features from the raw URL.

**Features.** 38 candidate lexical features were built from the URL (feature extractor version 2). 17 of them are used. These 17 leave out every path and query length or structure feature:

- Domain features: `hostname_length`, `tld_length`, `is_ip`, `has_port`, `hostname_hyphens`, `hostname_digits`, `has_punycode`, `is_shortener`, `hostname_entropy`, `is_https`.
- Subdomain shape features (new in Config D): `deep_subdomains`, `tld_in_subdomain`.
- Content flags: `suspicious_word_count`, `brand_in_host_outside_domain`, `num_at`, `double_slash_in_path`, `has_risky_extension`.

**Model.** Random Forest, Config D: 300 trees, `max_depth` 20, `min_samples_split` 2, `min_samples_leaf` 2, `max_features` 0.5, `class_weight` none. The decision threshold is 0.5.

**Results on the held-out test set** (57,171 URLs from both datasets):

| Metric | Value |
|---|---|
| Accuracy | 0.8778 |
| F1 | 0.8627 |
| ROC-AUC | 0.9357 |
| Precision | 0.8427 |
| Recall | 0.8838 |

**Config C and Config D.** Config C was the earlier model. It used PhiUSIIL only. It had a higher F1 on its own PhiUSIIL test set (0.952, against 0.909 for D). But it flagged 53 of 116 real websites from outside the datasets (about 45%). Config D flags 15 of 116 (about 13%). A tool that warns on real sites teaches people to ignore warnings, so D is deployed.

On the second dataset alone, Config D has a lower F1 (0.732) and ROC-AUC (0.836). Real login pages on subdomains can still score High. Examples are `accounts.google.com/signin` (88) and `online.bdo.com.ph/sso/login` (83). The model reads only the URL text. A subdomain plus a word like "login" looks like phishing to it.

**Risk bands.** The score is the phishing probability times 100. Low is below 30. Medium is 30 to 69. High is 70 and above.

**Dataset shortcut finding.** The first model (Lab 1) used all 34 features. It reached a test F1 of 0.9974. Yet it scored all 15 legitimate links from outside the dataset as phishing (scores 99 to 100), including `https://www.facebook.com/`. The cause: every legitimate URL in PhiUSIIL is a bare homepage. The model learned "a URL with a path is phishing". Config C (the earlier model) used 16 bias-robust features. Its F1 was about 0.95, but it still flagged many real sites with a subdomain, because PhiUSIIL has almost none. Config D adds the second dataset and subdomain shape features. Its F1 is lower. Its behavior on real sites is better. The outside checks use small sets of URLs (116 real, 40 phishing). They are an early warning, not a full evaluation.

The model files are in `phishing/artifacts/`: `phishlens_model.joblib` (44.9 MB), `phishlens_features.py` and `phishlens_metadata.json`. The first load takes longer than with Config C, because the file is larger. Load the artifacts with scikit-learn 1.9.1, the version pinned in `requirements.txt`.

## App features

- Sign up and log in with a username and password. Sign up also takes a name and an email.
- Search for people by username, name or exact email. Type at least 2 characters.
- Send and read messages. The open conversation refreshes every 3 seconds.
- Each chat has its own URL, `?chat=<uuid>`. A reload asks for login, then opens that chat.
- Links in the message text are clickable. Under the text, each unique link also gets a preview card with the host, a short path and a risk badge. The model scores each link. It never fetches the link.
- A Low link (badge "Looks safe") opens directly in a new tab, with no pop-up. A phishing link that the model rates Low will therefore open without a warning.
- A Medium or High link (badge "Suspicious" or "Likely phishing") has no address in the page. Clicking it opens the pop-up. The same rule applies if scoring fails.
- The pop-up shows a score from 0 to 100, a progress bar, a risk level (Low, Medium, High), the URL and plain reasons.
- The user can choose "Go back" or "Open anyway". If a link has no scheme, the app adds `http://`.
- The other person's messages show a round initials avatar on the left, outside a grey bubble. Your messages show on the right in a tinted bubble.
- The sidebar shows who is logged in, then **Find someone**, then **Your chats**, then Log out. The newest chat is first. The open chat is highlighted.
- The app never shows emails. Email search is exact match only.

### Demo links

These links are made up. Paste them into a message to try the pop-up.

| Link | Expected level |
|---|---|
| `http://gcash-verify.account-update-secure.xyz/login.php` | High |
| `http://192.168.1.1/login.php` | High |
| `https://bit.ly/abc` | High |
| `https://www.google.com` | Low |

### Performance notes

- Profiles are cached for 30 seconds. The cache clears after a signup.
- The chat list is cached for about 3 seconds. The cache clears after you send a message.
- The phishing model loads in a background thread when the server starts. Sign in never waits for it. A chat with links waits for that load, because each link is scored before it shows.
- The app shows no loading text.
- The conversation refresh reads only the messages.

## Status

**Done.** All milestones in `docs/MILESTONES.md` are checked:

- M0 to M6: scaffold, analyzer, storage layer, accounts, messaging UI, link warning, polish and docs.
- R1 to R5: restructure into a config package plus small apps.
- P1, P2: name and email on accounts.
- U1 to U4: chat list, user search, speed, list layout and avatars.

**Automated tests.** 93 tests pass. They run against `LocalStore` and `streamlit.testing.v1.AppTest`. A guard in `conftest.py` makes any test fail if it tries to create a `FirestoreStore`.

**Not covered or not done:**

- No automated tests run against a real Firestore database.
- CSS and screen rendering (bubbles, avatars, list rows) are not tested automatically.
- The app is not deployed. It runs on your own machine only.
- The desktop PhishLens app is not built here.

## Architecture

1. `app.py` sets up the page and picks the login screen or the chat screen.
2. `chat/utils.py` finds URLs in message text with a regex and builds the avatars.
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

## Run locally (no setup needed)

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py --server.address 127.0.0.1 --server.port 3000
```

Open `http://127.0.0.1:3000`. Without secrets, the app uses a local file `.local_store.json`.

## Firebase setup (Cloud Firestore)

1. Create a project in the Firebase console.
2. Open Build > Firestore Database. Create a database in production mode.
3. Open Project settings > Service accounts. Click "Generate new private key". A JSON file downloads.
4. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`. Paste the values from the JSON file into the `[firebase]` table.
5. Run the same `streamlit run` command as above.

Never commit `.streamlit/secrets.toml`. It is in `.gitignore`.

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

**Model**

- It uses the URL text only. It does not fetch the page. Phishing on a hacked legitimate site, or behind a short clean-looking URL, can be missed.
- A link rated Low opens with no pop-up. A phishing link that scores Low is not warned.
- Real login pages on subdomains can still score High, for example `accounts.google.com/signin` (88).
- On the second dataset alone, Config D has a lower F1 (0.732). It is a harder test than PhiUSIIL.
- The data is mostly from 2023. Newer attacker techniques can be missed.
- The test sets have far more phishing links than real browsing. Real precision can differ from the test results.
- The HTTPS dependence and domain-grouped checks in the notebook were measured for Config C. They were not measured again for Config D.
- The outside-URL checks (116 real, 40 phishing) are small. The model checks no blocklists, domain age or WHOIS data.
- The score is decision support. It is not a verdict.

**App**

- Auth is demo-grade: username and password, scrypt hash, no Firebase Auth, no rate limit, no password reset.
- The reasons are rule-based from the feature values. They explain the URL, not the model's internal decision.
- The app polls every 3 seconds and reads the whole conversation each time.
- `LocalStore` is for one server process only.
- There is no public deployment and no automated test against real Firestore.
