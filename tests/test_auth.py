import base64
import json
import time

import pytest

from backend.auth import AuthError, validate_token


def _jwt(claims: dict) -> str:
    def seg(obj: dict) -> str:
        raw = json.dumps(obj).encode()
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

    return f"{seg({'alg': 'RS256', 'typ': 'JWT'})}.{seg(claims)}.fakesignature"


def test_demo_token_accepted():
    claims = validate_token("demo-token")
    assert claims["demo"] is True


def test_missing_and_bad_tokens_rejected(client):
    assert client.post("/knowledge/search", json={"query": "pto"}).status_code == 401
    resp = client.post(
        "/knowledge/search",
        json={"query": "pto"},
        headers={"Authorization": "Bearer not-a-token"},
    )
    assert resp.status_code == 401


def test_well_formed_claims_accepted():
    token = _jwt(
        {
            "iss": "https://login.microsoftonline.com/tenant-id/v2.0",
            "aud": "api://copilot-enterprise-connectors",
            "exp": int(time.time()) + 3600,
            "sub": "user-1",
        }
    )
    assert validate_token(token)["sub"] == "user-1"


def test_expired_token_rejected():
    token = _jwt(
        {
            "iss": "https://login.microsoftonline.com/tenant-id/v2.0",
            "aud": "api://copilot-enterprise-connectors",
            "exp": int(time.time()) - 60,
        }
    )
    with pytest.raises(AuthError):
        validate_token(token)


def test_wrong_audience_and_issuer_rejected():
    base = {"exp": int(time.time()) + 3600}
    with pytest.raises(AuthError):
        validate_token(
            _jwt(
                {
                    **base,
                    "iss": "https://login.microsoftonline.com/t/v2.0",
                    "aud": "api://someone-else",
                }
            )
        )
    with pytest.raises(AuthError):
        validate_token(
            _jwt(
                {
                    **base,
                    "iss": "https://evil.example.com/",
                    "aud": "api://copilot-enterprise-connectors",
                }
            )
        )
