import pytest
from app.auth.jwt_handler import create_token, verify_token, TokenData


def test_create_and_verify_token():
    token = create_token(subject="user")
    data = verify_token(token)
    assert data is not None
    assert data.subject == "user"


def test_verify_invalid_token_returns_none():
    result = verify_token("invalid.token.here")
    assert result is None


def test_verify_empty_token_returns_none():
    result = verify_token("")
    assert result is None
