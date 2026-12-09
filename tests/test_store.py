import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import store  # noqa: E402
from core.backends.local import LocalStore  # noqa: E402


@pytest.fixture
def s(tmp_path):
    return LocalStore(tmp_path / "store.json")


def test_conversation_id_is_sorted():
    assert store.conversation_id("bob", "alice") == "alice__bob"
    assert store.conversation_id("alice", "bob") == "alice__bob"


def test_create_user_and_list(s):
    assert s.create_user("alice", "pass1234") is True
    assert s.create_user("bob", "pass1234") is True
    assert s.list_users() == ["alice", "bob"]


def test_duplicate_username_is_rejected(s):
    assert s.create_user("alice", "pass1234") is True
    assert s.create_user("alice", "other5678") is False
    assert s.create_user("ALICE", "other5678") is False
    assert s.list_users() == ["alice"]


def test_bad_username_and_password_raise(s):
    with pytest.raises(ValueError):
        s.create_user("a", "pass1234")
    with pytest.raises(ValueError):
        s.create_user("has_underscore", "pass1234")
    with pytest.raises(ValueError):
        s.create_user("alice", "abc")


def test_send_and_get_conversation(s):
    s.create_user("alice", "pass1234")
    s.create_user("bob", "pass1234")
    s.create_user("carol", "pass1234")
    s.send_message("alice", "bob", "hi bob")
    s.send_message("bob", "alice", "hi alice")
    s.send_message("alice", "carol", "secret for carol")
    msgs = s.get_conversation("bob", "alice")
    assert [m["text"] for m in msgs] == ["hi bob", "hi alice"]
    assert msgs[0]["sender"] == "alice"
    assert msgs[0]["recipient"] == "bob"
    assert msgs[0]["conversation_id"] == "alice__bob"
    assert [m["text"] for m in s.get_conversation("alice", "carol")] == ["secret for carol"]


def test_empty_conversation(s):
    assert s.get_conversation("alice", "bob") == []


def test_data_is_saved_to_disk(tmp_path):
    path = tmp_path / "store.json"
    LocalStore(path).create_user("alice", "pass1234")
    assert LocalStore(path).list_users() == ["alice"]


def test_verify_user(s):
    s.create_user("alice", "pass1234")
    assert s.verify_user("alice", "pass1234") is True
    assert s.verify_user("Alice", "pass1234") is True
    assert s.verify_user("alice", "wrong") is False
    assert s.verify_user("nobody", "pass1234") is False
