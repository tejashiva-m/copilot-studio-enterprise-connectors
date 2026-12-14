# Copilot Studio setup guide — enterprise knowledge + IT service agent

Step-by-step guide for standing up the agent this kit supports. This is a
**setup guide**: the connector definitions, backend, and flow in this repo
are ready to import/connect, but they have not been deployed to a
Microsoft 365 tenant. Steps below assume a tenant with Copilot Studio
licensing, a Power Platform environment, and permissions to register
Entra ID applications and create custom connectors.

## 0. Prerequisites

- Power Platform environment (dev) with Dataverse, in the right region
  for data residency.
- Azure subscription for the backend (App Service) and Key Vault.
- Entra ID app registration for the backend API:
  - Expose an API scope `access_as_user`
    (Application ID URI `api://copilot-enterprise-connectors`).
  - Add the custom connector redirect URL
    (`https://global.consent.azure-apim.net/redirect`) once connectors exist.
- Backend deployed and reachable over HTTPS (see `infra/main.bicep`),
  with `DEMO_MODE=false` and real JWKS token validation enabled
  (see `backend/auth.py` for where that plugs in).

## 1. Create the agent

1. Copilot Studio portal → select the dev environment → **Create → New agent**.
2. Name it (e.g. "Enterprise IT & Policy Assistant"), set language and
   icon, and write instructions that scope it: answer policy questions
   from approved sources, help with IT tickets, escalate only
   high/critical tickets, always cite sources, never invent policy.
3. Keep generative orchestration on so the agent can choose actions
   (connector operations, flows) based on their descriptions — which is
   why the connector summaries/descriptions in `connectors/` are written
   for tool selection.

## 2. Add the custom connectors as actions

1. Power Apps portal → **Custom connectors → New custom connector →
   Import an OpenAPI file** → upload
   `connectors/enterprise-knowledge-connector.json`.
2. On the General page, set **Host** to the deployed backend hostname
   (replace `YOUR-BACKEND.azurewebsites.net`).
3. On the Security page, confirm OAuth 2.0 (generic) with the Entra ID
   authorization/token URLs from the definition; paste the app
   registration client ID/secret (store the secret in Key Vault; rotate
   per policy). Copy the generated redirect URL back into the app
   registration.
4. Repeat for `connectors/it-service-connector.json`.
5. Test each operation in the connector's **Test** tab with a signed-in
   test user (SearchKnowledge, GetPolicyDocument, CreateTicket,
   GetTicketStatus, ListMyTickets).
6. Back in Copilot Studio → **Actions → Add an action** → pick each
   connector operation. Review the input/output mapping; mark
   `requester_email` to be filled from the signed-in user's profile
   variable rather than asked in chat where possible.

## 3. Configure authentication (Entra ID)

1. Agent **Settings → Security → Authentication** → **Authenticate with
   Microsoft** (Entra ID) so users sign in and the agent gets a token for
   connector calls; require sign-in for ticket actions.
2. Confirm the token audience matches the backend's expected audience
   (`api://copilot-enterprise-connectors`) and that the backend validates
   issuer, audience, expiry, and signature (JWKS) — the claim checks are
   in `backend/auth.py`; signature verification is the production step.
3. Apply least privilege on the data side: Graph permissions such as
   `Sites.Read.All` (or `Sites.Selected` per site), `User.Read`, and a
   Dataverse application user with a scoped security role — never
   tenant-wide admin consent by default.

## 4. Add a SharePoint knowledge source

1. Agent **Knowledge → Add knowledge → SharePoint** → select the HR/IT
   policy site libraries the agent may ground on.
2. Verify the agent's identity/permissions only expose libraries intended
   for all staff; test with a user who lacks access to a restricted
   library and confirm answers don't leak its content (security trimming
   follows the signed-in user).
3. Decide the split: SharePoint knowledge source for broad document
   grounding; the SearchKnowledge connector action for curated,
   citation-controlled answers from the backend index.

## 5. Add the escalation flow

Follow `flows/README.md` to import/recreate the ticket-escalation
approval flow, then add it as an action and map variables
(ticket ID, title, priority, requester, reason).

## 6. Test pane checks

In the Copilot Studio **test pane**, verify at minimum:

- "How many PTO days do I get?" → grounded answer with source citation
  (SearchKnowledge or SharePoint knowledge).
- "Show me the full PTO policy" → GetPolicyDocument with the right ID.
- "My VPN keeps dropping, open a ticket" → agent collects details,
  confirms, CreateTicket returns an INC id.
- "What's the status of INC-1001?" → GetTicketStatus.
- "Show my tickets" → ListMyTickets for the signed-in user only.
- "Escalate INC-1001, it's blocking the team" → approval flow triggers;
  approve in Teams; requester email + channel post + agent reply arrive.
- Negative checks: signed-out user can't create tickets; a question
  outside scope gets a polite refusal, not an invented policy.

## 7. Publish to Teams

1. **Publish** the agent, then **Channels → Microsoft Teams → Turn on**;
   submit for admin approval if your tenant requires it.
2. Pilot with a small group, watch conversation transcripts/analytics
   for failed action calls and unanswered questions, fix connector
   descriptions/instructions, then roll out.
3. ALM: keep agent + connectors + flow in a **solution**; promote
   dev → test → prod with connection references and environment
   variables; re-run the test-pane checks in each environment.
