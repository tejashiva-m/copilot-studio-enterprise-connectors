"""In-memory IT ticket store.

Stands in for the ITSM system (ServiceNow, Dataverse table, etc.) a
production agent action would create and read tickets in.
"""

from __future__ import annotations

import itertools
from datetime import datetime, timezone

_counter = itertools.count(1003)

_tickets: dict[str, dict] = {
    "INC-1001": {
        "ticket_id": "INC-1001",
        "title": "VPN drops on home network",
        "description": "VPN disconnects every ~20 minutes since Monday.",
        "priority": "medium",
        "status": "in_progress",
        "requester_email": "demo.user@example.com",
        "created_at": "2026-12-10T14:00:00Z",
    },
    "INC-1002": {
        "ticket_id": "INC-1002",
        "title": "Request second monitor",
        "description": "Standard 27-inch monitor for hybrid desk setup.",
        "priority": "low",
        "status": "open",
        "requester_email": "demo.user@example.com",
        "created_at": "2026-12-11T09:30:00Z",
    },
}


def create_ticket(
    title: str, description: str, priority: str, requester_email: str
) -> dict:
    ticket_id = f"INC-{next(_counter)}"
    ticket = {
        "ticket_id": ticket_id,
        "title": title,
        "description": description,
        "priority": priority,
        "status": "open",
        "requester_email": requester_email,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    _tickets[ticket_id] = ticket
    return ticket


def get_ticket(ticket_id: str) -> dict | None:
    return _tickets.get(ticket_id)


def list_tickets(requester_email: str) -> list[dict]:
    return [
        t for t in _tickets.values() if t["requester_email"] == requester_email
    ]
