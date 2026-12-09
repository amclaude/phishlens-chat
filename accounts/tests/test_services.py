from accounts import models, services


def test_hash_and_verify():
    salt, pw_hash = services.hash_password("correct horse")
    assert services.verify_password("correct horse", salt, pw_hash) is True
    assert services.verify_password("wrong", salt, pw_hash) is False


def test_salt_is_random():
    salt1, hash1 = services.hash_password("same password")
    salt2, hash2 = services.hash_password("same password")
    assert salt1 != salt2
    assert hash1 != hash2


def test_plain_password_is_not_stored():
    salt, pw_hash = services.hash_password("secret123")
    assert "secret123" not in salt
    assert "secret123" not in pw_hash


def test_bad_stored_values_do_not_verify():
    assert services.verify_password("x", "not-hex", "not-hex") is False


def test_normalize_username():
    assert models.normalize_username("  AliCE ") == "alice"
