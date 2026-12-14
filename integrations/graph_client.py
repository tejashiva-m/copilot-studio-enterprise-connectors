"""Microsoft Graph client patterns (mock transport by default).

Real endpoints modeled here:
  * SharePoint content search — POST https://graph.microsoft.com/v1.0/search/query
    (entityTypes: ["driveItem", "listItem"]; delegated permission Sites.Read.All)
  * User profile — GET https://graph.microsoft.com/v1.0/users/{upn}
    (delegated permission User.Read / User.Read.All)
  * Teams channel message —
    POST https://graph.microsoft.com/v1.0/teams/{team-id}/channels/{channel-id}/messages
    (delegated permission ChannelMessage.Send)

Mock mode (default) returns realistic-shaped fixtures and never touches
the network. Real mode is env-gated: set GRAPH_MODE=real plus
ENTRA_TENANT_ID / ENTRA_CLIENT_ID / ENTRA_CLIENT_SECRET, and the client
acquires an app-only token via MSAL client credentials before calling
Graph with httpx. That path is structured here but is not executed in
this demo (no tenant credentials exist for it).
"""

from __future__ import annotations

import os

GRAPH_BASE = "https://graph.microsoft.com/v1.0"


class GraphClient:
    def __init__(self, mode: str | None = None) -> None:
        self.mode = mode or os.environ.get("GRAPH_MODE", "mock")

    # ------------------------------------------------------------ internals
    def _acquire_token(self) -> str:
        """MSAL client-credentials flow (real mode only, not run in demo)."""
        tenant = os.environ["ENTRA_TENANT_ID"]
        client_id = os.environ["ENTRA_CLIENT_ID"]
        secret = os.environ["ENTRA_CLIENT_SECRET"]
        import msal  # imported lazily; not a demo dependency

        app = msal.ConfidentialClientApplication(
            client_id,
            authority=f"https://login.microsoftonline.com/{tenant}",
            client_credential=secret,
        )
        result = app.acquire_token_for_client(
            scopes=["https://graph.microsoft.com/.default"]
        )
        if "access_token" not in result:
            raise RuntimeError(f"Token acquisition failed: {result.get('error')}")
        return result["access_token"]

    def _request(self, method: str, path: str, json_body: dict | None = None) -> dict:
        if self.mode != "real":
            raise RuntimeError("_request is only used in real mode")
        import httpx

        token = self._acquire_token()
        response = httpx.request(
            method,
            f"{GRAPH_BASE}{path}",
            json=json_body,
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    # ------------------------------------------------------------ operations
    def search_sharepoint(self, query: str, size: int = 5) -> dict:
        """Search SharePoint/OneDrive content via Graph Search API."""
        if self.mode == "mock":
            return {
                "value": [
                    {
                        "hitsContainers": [
                            {
                                "total": 1,
                                "hits": [
                                    {
                                        "hitId": "mock-hit-1",
                                        "rank": 1,
                                        "summary": (
                                            f"Mock SharePoint result for '{query}': "
                                            "PTO accrual and approval rules."
                                        ),
                                        "resource": {
                                            "name": "PTO Policy.docx",
                                            "webUrl": (
                                                "https://contoso.sharepoint.com/"
                                                "sites/HR/Shared Documents/PTO Policy.docx"
                                            ),
                                        },
                                    }
                                ],
                            }
                        ]
                    }
                ],
                "_mock": True,
            }
        body = {
            "requests": [
                {
                    "entityTypes": ["driveItem", "listItem"],
                    "query": {"queryString": query},
                    "from": 0,
                    "size": size,
                }
            ]
        }
        return self._request("POST", "/search/query", body)

    def get_user_profile(self, user_principal_name: str) -> dict:
        """Get a user profile (permission: User.Read.All for other users)."""
        if self.mode == "mock":
            return {
                "id": "mock-user-id",
                "displayName": "Demo User",
                "userPrincipalName": user_principal_name,
                "mail": user_principal_name,
                "jobTitle": "Senior Cloud DevOps / AI Platform Engineer",
                "department": "IT",
                "_mock": True,
            }
        return self._request("GET", f"/users/{user_principal_name}")

    def send_channel_message(self, team_id: str, channel_id: str, message: str) -> dict:
        """Post a Teams channel message (permission: ChannelMessage.Send)."""
        if self.mode == "mock":
            return {
                "id": "mock-message-id",
                "messageType": "message",
                "body": {"contentType": "html", "content": message},
                "channelIdentity": {"teamId": team_id, "channelId": channel_id},
                "_mock": True,
            }
        body = {"body": {"contentType": "html", "content": message}}
        return self._request(
            "POST", f"/teams/{team_id}/channels/{channel_id}/messages", body
        )
