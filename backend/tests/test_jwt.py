"""
Unit tests for JWT token generation, hashing, and validation.
These are pure-logic tests — no database or network required.
"""
import pytest
from datetime import timedelta
from jose import JWTError

from app.auth.jwt_handler import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_access_token,
)
from app.utils.exceptions import AuthenticationException


# ── Password hashing ──────────────────────────────────────────────────────────

class TestPasswordHashing:

    def test_hash_password_returns_string(self):
        result = hash_password("myPassword123")
        assert isinstance(result, str)
        assert len(result) > 0

    def test_hash_is_not_plaintext(self):
        plain = "myPassword123"
        hashed = hash_password(plain)
        assert hashed != plain

    def test_same_password_produces_different_hashes(self):
        """bcrypt generates a new salt each time."""
        h1 = hash_password("samePassword")
        h2 = hash_password("samePassword")
        assert h1 != h2

    def test_verify_correct_password(self):
        plain = "CorrectPassword!"
        hashed = hash_password(plain)
        assert verify_password(plain, hashed) is True

    def test_verify_wrong_password(self):
        hashed = hash_password("correct")
        assert verify_password("wrong", hashed) is False

    def test_verify_empty_password_fails(self):
        hashed = hash_password("notempty")
        assert verify_password("", hashed) is False

    def test_verify_case_sensitive(self):
        hashed = hash_password("Password")
        assert verify_password("password", hashed) is False
        assert verify_password("PASSWORD", hashed) is False
        assert verify_password("Password", hashed) is True


# ── Access token creation & decoding ─────────────────────────────────────────

class TestAccessToken:

    PAYLOAD = {
        "user_id": "test-user-123",
        "username": "testuser",
        "role": "operator",
    }

    def test_create_token_returns_string(self):
        token = create_access_token(self.PAYLOAD)
        assert isinstance(token, str)
        assert len(token) > 10

    def test_decode_valid_token_returns_payload(self):
        token = create_access_token(self.PAYLOAD)
        decoded = decode_access_token(token)
        assert decoded["user_id"] == self.PAYLOAD["user_id"]
        assert decoded["username"] == self.PAYLOAD["username"]
        assert decoded["role"] == self.PAYLOAD["role"]

    def test_decoded_token_has_exp_and_iat(self):
        token = create_access_token(self.PAYLOAD)
        decoded = decode_access_token(token)
        assert "exp" in decoded
        assert "iat" in decoded

    def test_exp_is_after_iat(self):
        token = create_access_token(self.PAYLOAD)
        decoded = decode_access_token(token)
        assert decoded["exp"] > decoded["iat"]

    def test_custom_expiry(self):
        token = create_access_token(self.PAYLOAD, expires_delta=timedelta(hours=2))
        decoded = decode_access_token(token)
        # Token should exist and decode correctly
        assert decoded["user_id"] == self.PAYLOAD["user_id"]

    def test_expired_token_raises_authentication_exception(self):
        # Create token that expired immediately
        token = create_access_token(self.PAYLOAD, expires_delta=timedelta(seconds=-1))
        with pytest.raises(AuthenticationException):
            decode_access_token(token)

    def test_invalid_token_raises_authentication_exception(self):
        with pytest.raises(AuthenticationException):
            decode_access_token("this.is.not.a.valid.jwt")

    def test_tampered_token_raises_authentication_exception(self):
        token = create_access_token(self.PAYLOAD)
        # Corrupt the signature
        parts = token.split(".")
        parts[2] = "invalidsignature"
        tampered = ".".join(parts)
        with pytest.raises(AuthenticationException):
            decode_access_token(tampered)

    def test_empty_token_raises_authentication_exception(self):
        with pytest.raises(AuthenticationException):
            decode_access_token("")

    def test_different_payloads_produce_different_tokens(self):
        t1 = create_access_token({"user_id": "u1", "username": "a", "role": "admin"})
        t2 = create_access_token({"user_id": "u2", "username": "b", "role": "operator"})
        assert t1 != t2

    def test_payload_fields_preserved(self):
        payload = {"user_id": "abc", "username": "myuser", "role": "investigator", "extra": "field"}
        token = create_access_token(payload)
        decoded = decode_access_token(token)
        assert decoded["extra"] == "field"


# ── Refresh token ─────────────────────────────────────────────────────────────

class TestRefreshToken:

    PAYLOAD = {
        "user_id": "user-refresh-123",
        "username": "refreshuser",
        "role": "admin",
    }

    def test_create_refresh_token_returns_string(self):
        token = create_refresh_token(self.PAYLOAD)
        assert isinstance(token, str)
        assert len(token) > 10

    def test_refresh_token_is_decodable(self):
        token = create_refresh_token(self.PAYLOAD)
        decoded = decode_access_token(token)
        assert decoded["user_id"] == self.PAYLOAD["user_id"]
        assert decoded["username"] == self.PAYLOAD["username"]

    def test_refresh_token_has_longer_expiry_than_access_token(self):
        access = create_access_token(self.PAYLOAD)
        refresh = create_refresh_token(self.PAYLOAD)
        decoded_access = decode_access_token(access)
        decoded_refresh = decode_access_token(refresh)
        # Refresh token should expire later
        assert decoded_refresh["exp"] > decoded_access["exp"]

    def test_refresh_token_different_from_access_token(self):
        access = create_access_token(self.PAYLOAD)
        refresh = create_refresh_token(self.PAYLOAD)
        assert access != refresh
