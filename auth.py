"""Password hashing with hashlib.scrypt. Demo-grade auth."""
import hashlib
import hmac
import os

N, R, P = 2**14, 8, 1


def _scrypt(password, salt):
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=N, r=R, p=P, dklen=32)


def hash_password(password):
    """Return (salt_hex, hash_hex) using a fresh random salt."""
    salt = os.urandom(16)
    return salt.hex(), _scrypt(password, salt).hex()


def verify_password(password, salt_hex, hash_hex):
    try:
        expected = bytes.fromhex(hash_hex)
        actual = _scrypt(password, bytes.fromhex(salt_hex))
    except ValueError:
        return False
    return hmac.compare_digest(actual, expected)
