"""FastAPI backend implementing the custom-connector actions.

The routes here match the OpenAPI 2.0 definitions in ../connectors/
exactly, so a Copilot Studio / Power Automate custom connector imported
from those files can call this backend once it is hosted (e.g. on Azure
App Service — see ../infra/main.bicep) and Entra ID auth is configured.

Run locally:
    uvicorn backend.app:app --reload --port 8000
    # then: curl -H "Authorization: Bearer demo-token" localhost:8000/health
"""

from __future__ import annotations

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field

from backend import knowledge, tickets
from backend.auth import AuthError, validate_token

app = FastAPI(
    title="Copilot Studio Enterprise Connectors Backend",
    description=(
        "Backend for the enterprise-knowledge and it-service custom "
        "connectors. Local demo: in-memory data, stub auth pattern."
    ),
    version="0.1.0",
)


def require_auth(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1].strip()
    try:
        return validate_token(token)
    except AuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


# ---------------------------------------------------------------- models

class SearchRequest(BaseModel):
    query: str = Field(..., description="Natural-language question or keywords")
    top_k: int = Field(default=3, ge=1, le=8)


class CreateTicketRequest(BaseModel):
    title: str
    description: str
    priority: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    requester_email: str


# ---------------------------------------------------------------- routes

@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "copilot-enterprise-connectors"}


@app.post("/knowledge/search", dependencies=[Depends(require_auth)])
def search_knowledge(body: SearchRequest) -> dict:
    """Connector action: SearchKnowledge."""
    results = knowledge.search(body.query, top_k=body.top_k)
    return {"query": body.query, "count": len(results), "results": results}


@app.get("/knowledge/policies/{policy_id}", dependencies=[Depends(require_auth)])
def get_policy_document(policy_id: str) -> dict:
    """Connector action: GetPolicyDocument."""
    policy = knowledge.get_policy(policy_id)
    if policy is None:
        raise HTTPException(status_code=404, detail=f"Policy {policy_id} not found")
    return policy


@app.post("/tickets", status_code=201, dependencies=[Depends(require_auth)])
def create_ticket(body: CreateTicketRequest) -> dict:
    """Connector action: CreateTicket."""
    return tickets.create_ticket(
        title=body.title,
        description=body.description,
        priority=body.priority,
        requester_email=body.requester_email,
    )


@app.get("/tickets/{ticket_id}", dependencies=[Depends(require_auth)])
def get_ticket_status(ticket_id: str) -> dict:
    """Connector action: GetTicketStatus."""
    ticket = tickets.get_ticket(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    return ticket


@app.get("/tickets", dependencies=[Depends(require_auth)])
def list_my_tickets(requester_email: str = Query(...)) -> dict:
    """Connector action: ListMyTickets."""
    items = tickets.list_tickets(requester_email)
    return {"requester_email": requester_email, "count": len(items), "tickets": items}
