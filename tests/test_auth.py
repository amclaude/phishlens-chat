import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import auth  # noqa: E402


def test_hash_and_verify():
    salt, pw_hash = auth.hash_password("correct horse")
    assert auth.verify_password("correct horse", salt, pw_hash) is True
    assert auth.verify_password("wrong", salt, pw_hash) is False


def test_salt_is_random():
    salt1, hash1 = auth.hash_password("same password")
    salt2, hash2 = auth.hash_password("same password")
    assert salt1 != salt2
    assert hash1 != hash2


def test_plain_password_is_not_stored():
    salt, pw_hash = auth.hash_password("secret123")
    assert "secret123" not in salt
    assert "secret123" not in pw_hash


def test_bad_stored_values_do_not_verify():
    assert auth.verify_password("x", "not-hex", "not-hex") is False
