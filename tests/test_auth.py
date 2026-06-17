from datetime import date

import pytest
from jose import JWTError

from app.auth import create_access_token, decode_token, hash_password, verify_password
from app.models import UserRole


def test_hash_and_verify_password():
    hashed = hash_password("secret")
    assert verify_password("secret", hashed)
    assert not verify_password("wrong", hashed)


def test_create_and_decode_token():
    token = create_access_token(1, UserRole.employee.value)
    payload = decode_token(token)
    assert payload["sub"] == "1"
    assert payload["role"] == "employee"


def test_invalid_token_raises():
    with pytest.raises(JWTError):
        decode_token("not.a.token")
