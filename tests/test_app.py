
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from core import db as core_db
from core.backends.local import LocalStore

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Always use LocalStore, whatever secrets exist on this machine.
    monkeypatch.setattr(core_db, "choose_store", lambda secrets: LocalStore(tmp_path / "s.json"))
    st.cache_resource.clear()
    yield AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    st.cache_resource.clear()


def test_starts_on_login_screen(app):
    at = app.run()
    assert not at.exception
    assert [t.value for t in at.title] == ["PhishLens Chat"]
    assert [t.label for t in at.tabs] == ["Log in", "Sign up"]
    assert not any("Storage:" in c.value for c in at.caption)


def test_wrong_login_shows_error(app):
    at = app.run()
    at.text_input(key="login_user").input("nobody")
    at.text_input(key="login_pass").input("wrong")
    at.button(key="login_btn").click().run()
    assert [e.value for e in at.error] == ["Wrong username or password."]


def test_signup_then_link_button_opens_warning(app, tmp_path):
    db = LocalStore(tmp_path / "s.json")
    db.create_user("bob", "pass1234", "Bob B", "bob@example.com")
    db.send_message("bob", "alice", "check http://185.23.44.9/verify/login.php now")
    at = app.run()
    at.text_input(key="signup_name").input("Alice A")
    at.text_input(key="signup_email").input("alice@example.com")
    at.text_input(key="signup_user").input("alice")
    at.text_input(key="signup_pass").input("pass1234")
    at.button(key="signup_btn").click().run()
    assert not at.exception
    assert at.session_state["user"] == "alice"
    link_buttons = [b for b in at.button if b.key and b.key.startswith("link_")]
    assert len(link_buttons) == 1
    link_buttons[0].click().run()
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "Risk score" in text
    assert "IP address" in text
