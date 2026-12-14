"""Entra ID-style bearer token validation (demo stub pattern).

What this module does locally:
  * Parses a JWT's header/payload (base64url, no signature check).
  * Checks issuer, audience, and expiry claims.
  * In DEMO_MODE (default), accepts the documented demo token so the
    connector contract can be exercised without a Microsoft 365 tenant.

Where real validation plugs in (production):
  * Fetch the tenant JWKS from
    https://login.microsoftonline.com/{tenant_id}/discovery/v2.0/keys
  * Verify the RS256 signature against the key matching the token's `kid`
    (e.g. with PyJWT + cryptography, or msal / azure-identity helpers).
  * Then apply the same issuer/audience/expiry checks below, plus any
    app-role / scope checks (e.g. require the `access_as_user` scope).

This is a stub pattern for local demonstration. It is NOT production auth:
an unsigned or wrongly-signed token with well-formed claims would pass the
claim checks here, which is exactly why the JWKS signature step matters.
"""

from __future__ import annotations

import base64
import json
import os
import time

DEMO_TOKEN = "demo-token"
EXPECTED_AUDIENCE = os.environ.get(
    "ENTRA_EXPECTED_AUDIENCE", "api://copilot-enterprise-connectors"
)
EXPECTED_ISSUER_FRAGMENT = "login.microsoftonline.com"


def demo_mode() -> bool:
    return os.environ.get("DEMO_MODE", "true").lower() in ("1", "true", "yes")


class AuthError(Exception):
    """Raised when a bearer token fails validation."""


def _b64url_decode(segment: str) -> dict:
    padding = "=" * (-len(segment) % 4)
    raw = base64.urlsafe_b64decode(segment + padding)
    return json.loads(raw.decode("utf-8"))


def parse_jwt_claims(token: str) -> dict:
    """Decode JWT claims without verifying the signature (demo only)."""
    parts = token.split(".")
    if len(parts) != 3:
        raise AuthError("Token is not a well-formed JWT")
    try:
        return _b64url_decode(parts[1])
    except Exception as exc:  # malformed base64 / JSON
        raise AuthError("Token payload could not be decoded") from exc


def validate_token(token: str | None) -> dict:
    """Validate a bearer token and return its claims (or demo claims).

    Raises AuthError on any failure.
    """
    if not token:
        raise AuthError("Missing bearer token")

    if demo_mode() and token == DEMO_TOKEN:
        return {
            "sub": "demo-user",
            "name": "Demo User",
            "preferred_username": "demo.user@example.com",
            "aud": EXPECTED_AUDIENCE,
            "iss": "https://login.microsoftonline.com/demo-tenant/v2.0",
            "demo": True,
        }

    claims = parse_jwt_claims(token)

    issuer = str(claims.get("iss", ""))
    if EXPECTED_ISSUER_FRAGMENT not in issuer:
        raise AuthError(f"Unexpected issuer: {issuer or '(missing)'}")

    audience = claims.get("aud")
    audiences = audience if isinstance(audience, list) else [audience]
    if EXPECTED_AUDIENCE not in audiences:
        raise AuthError(f"Unexpected audience: {audience!r}")

    exp = claims.get("exp")
    if exp is None or float(exp) <= time.time():
        raise AuthError("Token is expired or missing exp claim")

    # TODO(production): verify RS256 signature against tenant JWKS here,
    # before trusting any claim above. See module docstring.
    return claims
