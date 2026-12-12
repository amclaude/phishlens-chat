# Milestones

- [x] M0 Project scaffold: git init, venv, requirements, .gitignore, model/ artifacts, README skeleton
- [x] M1 Analyzer: analyzer.py with reasons + tests
- [x] M2 Storage layer: store.py (LocalStore + FirestoreStore) + tests
- [x] M3 Accounts: sign up / log in with scrypt hashing + tests
- [x] M4 Messaging UI: conversation view, send, auto-refresh
- [x] M5 Link warning: link buttons + st.dialog with risk score and reasons
- [x] M6 Polish and docs: README complete, AppTest smoke test, final test run

## Restructure

Django-style layout: config package plus small apps (models / services / views / tests).

- [x] R1 Config and core: config/settings.py, core/db.py, core/backends/
- [x] R2 Accounts app: models, services, views, tests
- [x] R3 Phishing app: services, reasons, views, artifacts, tests
- [x] R4 Chat app: models, services, utils, views, tests
- [x] R5 Thin app.py, pytest.ini, README structure section, final full test run

## Profile fields

- [x] P1 Name and email on user accounts: validation, unique email, both stores
- [x] P2 Display names in the UI and name and email fields on the signup form

## UI polish

- [x] U1 Sidebar chat list: your chats, newest first, open chat highlighted
- [x] U2 User search: username, name or exact email, no emails shown

## UI polish 2

- [x] U3 Speed: cached profiles and chats, one rerun per click, model preloaded, call-count test
- [x] U4 List layout and avatars: search above chats, tertiary list rows, initials avatars for everyone
