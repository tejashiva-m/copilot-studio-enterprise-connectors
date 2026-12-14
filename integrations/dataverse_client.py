"""Dataverse Web API CRUD patterns (mock transport by default).

Real endpoints modeled here (organization URL: https://{org}.crm.dynamics.com):
  * Create record — POST {org}/api/data/v9.2/{entity-set}
    e.g. POST .../api/data/v9.2/incidents  (returns 204 + OData-EntityId header)
  * Query records — GET {org}/api/data/v9.2/{entity-set}?$select=...&$filter=...&$top=...
  * Auth: Entra ID OAuth2, scope {org}/.default, with an application user
    in the Dataverse environment holding a security role for the tables used.

Mock mode (default) keeps records in memory and returns Dataverse-shaped
responses. Real mode is env-gated (DATAVERSE_MODE=real, DATAVERSE_ORG_URL,
Entra ID app settings) and is not executed in this demo.
"""

from __future__ import annotations

import os
import uuid
from urllib.parse import quote


def build_odata_query(
    select: list[str] | None = None,
    filter_expr: str | None = None,
    top: int | None = None,
    orderby: str | None = None,
) -> str:
    """Build an OData query string for a Dataverse Web API GET."""
    parts: list[str] = []
    if select:
        parts.append("$select=" + ",".join(select))
    if filter_expr:
        parts.append("$filter=" + quote(filter_expr, safe="()'=<> "))
    if orderby:
        parts.append("$orderby=" + quote(orderby, safe=" "))
    if top is not None:
        parts.append(f"$top={top}")
    return "&".join(parts)


class DataverseClient:
    def __init__(self, mode: str | None = None, org_url: str | None = None) -> None:
        self.mode = mode or os.environ.get("DATAVERSE_MODE", "mock")
        self.org_url = (
            org_url or os.environ.get("DATAVERSE_ORG_URL", "https://contoso.crm.dynamics.com")
        ).rstrip("/")
        self._store: dict[str, list[dict]] = {
            "incidents": [
                {
                    "incidentid": "00000000-0000-0000-0000-000000001001",
                    "title": "VPN drops on home network",
                    "prioritycode": 2,
                    "statecode": 0,
                }
            ]
        }

    def create_record(self, entity_set: str, data: dict) -> dict:
        """Create a record; returns the created row including its GUID."""
        if self.mode == "mock":
            record = dict(data)
            record.setdefault(f"{entity_set.rstrip('s')}id", str(uuid.uuid4()))
            self._store.setdefault(entity_set, []).append(record)
            return {**record, "_mock": True}
        raise RuntimeError(
            "Real Dataverse mode requires an environment + application user; "
            "see module docstring. Not executed in this demo."
        )

    def query_records(
        self,
        entity_set: str,
        select: list[str] | None = None,
        filter_expr: str | None = None,
        top: int | None = None,
    ) -> dict:
        """Query records; mock mode returns stored rows (filter not evaluated)."""
        query = build_odata_query(select=select, filter_expr=filter_expr, top=top)
        if self.mode == "mock":
            rows = list(self._store.get(entity_set, []))
            if select:
                rows = [{k: row.get(k) for k in select} for row in rows]
            if top is not None:
                rows = rows[:top]
            return {
                "@odata.context": f"{self.org_url}/api/data/v9.2/$metadata#{entity_set}",
                "value": rows,
                "_query": query,
                "_mock": True,
            }
        raise RuntimeError(
            "Real Dataverse mode requires an environment + application user; "
            "see module docstring. Not executed in this demo."
        )
