# Copilot Studio Enterprise Connectors

A demo integration kit for a Microsoft Copilot Studio enterprise agent:
Power Platform **custom connector** definitions (OpenAPI 2.0), a matching
**FastAPI backend** implementing those connector actions, mock-first
**Microsoft Graph / SharePoint / Dataverse** clients, a **Power Automate**
approval flow definition, Azure **Bicep** for hosting the backend, and
setup/decision guides.

The scenario: an employee-facing agent in Teams that answers policy
questions from enterprise knowledge, opens and tracks IT tickets, and
escalates high/critical tickets through an approval workflow.

## Architecture

```
Teams user
   │
   ▼
Copilot Studio agent ──(custom connector actions, Entra ID OAuth2)──► FastAPI backend
   │                                                                      │  ├─ knowledge search (in-memory demo index)
   ├── SharePoint knowledge source (grounding, security-trimmed)          │  └─ IT tickets (in-memory demo store)
   └── Power Automate flow action ──► approval ──► email + Teams post     │
                                                                          ▼
                                              Graph / SharePoint / Dataverse clients
                                              (mock transports locally; real endpoints documented)
```

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q

uvicorn backend.app:app --reload --port 8000
curl localhost:8000/health
curl -X POST localhost:8000/knowledge/search \
  -H "Authorization: Bearer demo-token" -H "Content-Type: application/json" \
  -d '{"query": "How many PTO days do I get?"}'
curl -X POST localhost:8000/tickets \
  -H "Authorization: Bearer demo-token" -H "Content-Type: application/json" \
  -d '{"title": "VPN drops", "description": "Drops every 20 minutes",
       "priority": "high", "requester_email": "demo.user@example.com"}'
```

Interactive API docs: http://localhost:8000/docs ·
OpenAPI: http://localhost:8000/openapi.json

## What's inside

| Path | What it is |
|---|---|
| `connectors/enterprise-knowledge-connector.json` | OpenAPI 2.0 custom connector: `SearchKnowledge`, `GetPolicyDocument` |
| `connectors/it-service-connector.json` | OpenAPI 2.0 custom connector: `CreateTicket`, `GetTicketStatus`, `ListMyTickets` |
| `backend/` | FastAPI app implementing exactly those actions; Entra ID-style JWT claim validation stub (`auth.py`), in-memory knowledge base + ticket store |
| `integrations/graph_client.py` | Graph patterns: SharePoint search, user profile, Teams channel message (mock transport; MSAL real-mode path structured, env-gated) |
| `integrations/sharepoint_client.py` | SharePoint document library list/download via Graph drives API shape |
| `integrations/dataverse_client.py` | Dataverse Web API create/query with OData query building |
| `flows/` | Power Automate ticket-escalation approval flow (export-style JSON) + import guide |
| `docs/copilot-studio-setup.md` | Step-by-step setup guide: agent, connector actions, Entra ID auth, SharePoint knowledge, test pane, publish to Teams |
| `docs/copilot-studio-vs-custom.md` | Decision matrix: Copilot Studio vs custom Azure-hosted agent |
| `infra/main.bicep` | App Service + Key Vault + App Insights + managed identity/RBAC for the backend |
| `tests/` | Pytest suite: backend actions, auth stub, connector↔backend contract, mock integrations, flow JSON |
| `.github/workflows/ci.yml` | CI: JSON/schema validation + pytest |

## How this maps to the AI Solutions Architect role

- **Copilot Studio custom agents, connectors, actions, authentication** —
  two import-ready custom connector definitions with agent-oriented
  summaries/descriptions and `x-ms-visibility`, Entra ID OAuth2 security
  definitions, and a setup guide covering agent creation, action wiring,
  and sign-in configuration.
- **SharePoint / Microsoft 365 / Power Automate / Dataverse integration** —
  SharePoint knowledge-source setup with security trimming, a Power
  Automate approval + notification flow triggered from an agent action,
  and a Dataverse Web API client with OData querying.
- **Microsoft Graph** — search, user profile, and Teams messaging client
  patterns with the real endpoints and required permissions documented
  (`Sites.Read.All`, `User.Read`, `ChannelMessage.Send`).
- **Entra ID secure data access** — bearer-token validation module
  (issuer/audience/expiry claims, JWKS signature step marked for
  production), least-privilege permission notes, Key Vault + managed
  identity in the Bicep template.
- **Evaluate Copilot Studio vs custom Azure-hosted** — decision matrix in
  `docs/copilot-studio-vs-custom.md` (control, latency, data residency,
  connector limits, ALM/environments, cost model) plus the hybrid pattern
  this kit uses.
- **Documentation / knowledge transfer** — setup guide, flow import
  guide, and this README written so an internal team can pick it up.

## Demo limits

Read this before drawing conclusions about production readiness:

- **No Microsoft 365 tenant is involved.** The connector definitions,
  backend, and flow are ready to import/connect, but nothing has been
  deployed to a tenant and there is no deployed Copilot Studio agent.
- **Graph / SharePoint / Dataverse clients run against mock transports**
  locally and return realistic-shaped fixtures. Real-mode code paths are
  structured and env-gated (MSAL client credentials, org URL, app
  registration) but are not executed here.
- **Auth validation is a stub pattern.** The backend parses JWT claims
  and checks issuer/audience/expiry, and in demo mode accepts the
  documented `demo-token`. It does not verify signatures; production
  requires JWKS verification against the tenant (marked in
  `backend/auth.py`).
- Knowledge passages and tickets are fictional, in-memory demo data —
  no real SharePoint index, ITSM, or Dataverse table behind them.
- Connector `host` and flow connection/ID values are placeholders.
- `infra/main.bicep` is **uncompiled** (no Azure CLI in the authoring
  environment); validate with `az bicep build` before deploying.
