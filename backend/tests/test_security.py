"""Unit tests for security utilities."""

import pytest
from backend.app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
)
from jose import jwt


class TestPasswordHashing:
    def test_hash_password(self):
        hashed = get_password_hash("test123")
        assert hashed != "test123"
        assert len(hashed) > 20

    def test_verify_correct_password(self):
        hashed = get_password_hash("securepass")
        assert verify_password("securepass", hashed) is True

    def test_verify_wrong_password(self):
        hashed = get_password_hash("securepass")
        assert verify_password("wrongpass", hashed) is False

    def test_different_hashes_same_password(self):
        h1 = get_password_hash("test")
        h2 = get_password_hash("test")
        # bcrypt generates different salts
        assert h1 != h2
        assert verify_password("test", h1) is True
        assert verify_password("test", h2) is True


class TestJWT:
    def test_create_access_token(self):
        token = create_access_token({"sub": "user@test.com", "role": "user"})
        assert isinstance(token, str)
        assert len(token) > 50

    def test_token_contains_claims(self):
        token = create_access_token({"sub": "user@test.com", "role": "admin"})
        from backend.app.core.config import settings

        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert payload["sub"] == "user@test.com"
        assert payload["role"] == "admin"
        assert "exp" in payload

    def test_token_expiry(self):
        token = create_access_token({"sub": "test@test.com"})
        from backend.app.core.config import settings

        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        assert "exp" in payload
