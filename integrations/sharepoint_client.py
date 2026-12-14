"""SharePoint document-library patterns via the Microsoft Graph drives API.

Real endpoints modeled here:
  * List library items —
    GET https://graph.microsoft.com/v1.0/sites/{site-id}/drives/{drive-id}/root/children
    (delegated permission Sites.Read.All, or Sites.Selected for least privilege)
  * Download a document —
    GET https://graph.microsoft.com/v1.0/sites/{site-id}/drives/{drive-id}/items/{item-id}/content
    (same permissions; Graph returns a 302 to a pre-authenticated URL)

Mock mode (default) returns realistic-shaped fixtures and never touches
the network. Real mode is env-gated (SHAREPOINT_MODE=real plus Entra ID
app registration settings) and reuses the MSAL client-credentials
pattern shown in graph_client.py; it is not executed in this demo.
"""

from __future__ import annotations

import os

GRAPH_BASE = "https://graph.microsoft.com/v1.0"


class SharePointClient:
    def __init__(self, mode: str | None = None) -> None:
        self.mode = mode or os.environ.get("SHAREPOINT_MODE", "mock")

    def list_documents(self, site_id: str, drive_id: str) -> dict:
        """List files in a SharePoint document library (drive root)."""
        if self.mode == "mock":
            return {
                "value": [
                    {
                        "id": "mock-item-1",
                        "name": "PTO Policy.docx",
                        "size": 18432,
                        "webUrl": (
                            "https://contoso.sharepoint.com/sites/HR/"
                            "Shared Documents/PTO Policy.docx"
                        ),
                        "file": {
                            "mimeType": (
                                "application/vnd.openxmlformats-officedocument"
                                ".wordprocessingml.document"
                            )
                        },
                        "lastModifiedDateTime": "2026-12-01T15:04:05Z",
                    },
                    {
                        "id": "mock-item-2",
                        "name": "Expense Policy.pdf",
                        "size": 94208,
                        "webUrl": (
                            "https://contoso.sharepoint.com/sites/Finance/"
                            "Shared Documents/Expense Policy.pdf"
                        ),
                        "file": {"mimeType": "application/pdf"},
                        "lastModifiedDateTime": "2026-11-18T10:22:31Z",
                    },
                ],
                "_mock": True,
            }
        raise RuntimeError(
            "Real SharePoint mode requires a tenant + Entra ID app "
            "registration; see module docstring. Not executed in this demo."
        )

    def download_document(self, site_id: str, drive_id: str, item_id: str) -> bytes:
        """Download document content bytes from a drive item."""
        if self.mode == "mock":
            return (
                b"[mock document content] In production this returns the "
                b"bytes from GET /sites/{site-id}/drives/{drive-id}"
                b"/items/{item-id}/content via Microsoft Graph."
            )
        raise RuntimeError(
            "Real SharePoint mode requires a tenant + Entra ID app "
            "registration; see module docstring. Not executed in this demo."
        )
