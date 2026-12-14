"""In-memory enterprise knowledge base with simple ranked search.

Stands in for the SharePoint / Azure AI Search index a production
Copilot Studio agent would query. Passages are fictional demo content.
"""

from __future__ import annotations

import re
from collections import Counter

PASSAGES: list[dict] = [
    {
        "id": "policy-pto",
        "title": "Paid Time Off Policy",
        "source": "SharePoint > HR Policies > PTO Policy",
        "content": (
            "Employees accrue 20 days of paid time off per year. PTO requests "
            "over five consecutive days need manager approval at least two "
            "weeks in advance and are submitted through the HR portal."
        ),
    },
    {
        "id": "policy-remote-work",
        "title": "Remote and Hybrid Work Policy",
        "source": "SharePoint > HR Policies > Remote Work",
        "content": (
            "Hybrid employees work from the office at least two days per week. "
            "Fully remote arrangements require director approval and a home "
            "network that meets the corporate VPN and endpoint security standard."
        ),
    },
    {
        "id": "policy-mfa",
        "title": "Password and MFA Standard",
        "source": "SharePoint > IT Security > Identity Standards",
        "content": (
            "All accounts require Microsoft Entra ID multi-factor authentication. "
            "Passwords must be at least 14 characters, and authenticator app or "
            "FIDO2 security keys are the approved second factors; SMS is disabled."
        ),
    },
    {
        "id": "policy-expense",
        "title": "Expense Reimbursement Policy",
        "source": "SharePoint > Finance > Expense Policy",
        "content": (
            "Business expenses under $75 need no receipt. Expenses of $75 or "
            "more require an itemized receipt and must be submitted within "
            "30 days through the finance portal for manager approval."
        ),
    },
    {
        "id": "policy-data-classification",
        "title": "Data Classification Standard",
        "source": "SharePoint > IT Security > Data Classification",
        "content": (
            "Data is classified Public, Internal, Confidential, or Restricted. "
            "Confidential and Restricted data must stay in approved Microsoft 365 "
            "locations with sensitivity labels and must never be pasted into "
            "unapproved external AI tools."
        ),
    },
    {
        "id": "policy-incident-escalation",
        "title": "Incident Escalation Procedure",
        "source": "SharePoint > IT Operations > Incident Management",
        "content": (
            "Severity 1 incidents page the on-call engineer immediately and "
            "escalate to the incident commander after 15 minutes without "
            "acknowledgement. Severity 2 incidents are triaged within one "
            "business hour through the IT service desk."
        ),
    },
    {
        "id": "policy-onboarding-it",
        "title": "New Hire IT Onboarding Checklist",
        "source": "SharePoint > IT Operations > Onboarding",
        "content": (
            "New hires receive a laptop, Entra ID account, and Microsoft 365 "
            "license on day one. Managers submit the onboarding request five "
            "business days before the start date so access groups are ready."
        ),
    },
    {
        "id": "policy-travel",
        "title": "Business Travel Policy",
        "source": "SharePoint > Finance > Travel Policy",
        "content": (
            "Flights over four hours may be booked in premium economy with "
            "manager approval. Hotel stays are capped at the published city "
            "rate, and all travel is booked through the approved travel portal."
        ),
    },
]

_STOPWORDS = {
    "a", "an", "the", "is", "are", "how", "what", "when", "where", "do",
    "does", "i", "we", "to", "of", "for", "in", "on", "and", "or", "my",
    "me", "can", "should", "with", "per",
}


def _tokens(text: str) -> list[str]:
    return [
        t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in _STOPWORDS
    ]


def search(query: str, top_k: int = 3) -> list[dict]:
    """Rank passages by query-token overlap (title matches weigh double)."""
    query_tokens = Counter(_tokens(query))
    if not query_tokens:
        return []
    scored = []
    for passage in PASSAGES:
        title_tokens = Counter(_tokens(passage["title"]))
        body_tokens = Counter(_tokens(passage["content"]))
        score = sum(
            min(count, title_tokens.get(tok, 0)) * 2
            + min(count, body_tokens.get(tok, 0))
            for tok, count in query_tokens.items()
        )
        if score > 0:
            scored.append({**passage, "score": score})
    scored.sort(key=lambda p: (-p["score"], p["id"]))
    return scored[:top_k]


def get_policy(policy_id: str) -> dict | None:
    for passage in PASSAGES:
        if passage["id"] == policy_id:
            return passage
    return None
