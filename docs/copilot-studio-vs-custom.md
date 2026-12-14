# Copilot Studio vs custom Azure-hosted agent — decision guide

Evaluating when to use Microsoft Copilot Studio versus a custom
Azure-hosted AI solution is an explicit responsibility of the AI
Solutions Architect role. This is the decision matrix used for this kit:
the connector/backend pattern here deliberately works for both — the same
backend actions can back a Copilot Studio agent (via custom connectors)
or a custom agent (via direct API/tool calls).

## Decision matrix

| Dimension | Copilot Studio | Custom Azure-hosted (e.g. FastAPI + Azure OpenAI / AI Foundry) |
|---|---|---|
| Time to first agent | Hours–days; visual authoring, built-in channels | Days–weeks; you build hosting, auth, UI/channel adapters |
| Control over orchestration | Generative orchestration + topics; limited low-level control | Full control: prompts, tool routing, retries, state, evals |
| Model choice | Microsoft-managed models; limited selection | Any model/endpoint (Azure OpenAI, Foundry, self-hosted), pinned versions |
| Data residency / region | Power Platform environment region; Microsoft-managed | Your Azure region/VNet; private endpoints, full network control |
| Connectors & integration | 1,000+ Power Platform connectors, custom connectors (OpenAPI 2.0), Power Automate flows | Anything you can code (REST, SDKs, queues); no connector catalog |
| Auth & secure data access | Entra ID sign-in built in; connector OAuth; security trimming via user context | You implement Entra ID/JWKS validation, RBAC, per-user trimming yourself |
| Latency / performance tuning | Platform-managed; limited tuning, connector call overhead | Tune everything: caching, streaming, concurrency, GPU/endpoint choice |
| Limits | Connector/action limits, message quotas, environment capacity, topic/action design constraints | Your infra limits; scale with App Service/AKS/Functions |
| ALM / environments | Solutions, dev/test/prod environments, managed solutions, pipelines | Standard Git + CI/CD (GitHub Actions/Azure DevOps), IaC (Bicep/Terraform) |
| Cost model | Per-message / capacity licensing (Copilot Studio messages, M365 Copilot add-ons) | Consumption: Azure OpenAI tokens + compute + storage; predictable at high volume, wasteful if idle |
| Observability | Built-in analytics/transcripts; export for deeper analysis | Full telemetry: App Insights, custom evals, tracing, cost per request |
| Governance | Power Platform DLP policies, environment strategy, admin center | Azure Policy, RBAC, Key Vault, your own guardrails/eval gates |
| Team skills | Low-code friendly; business/IT makers can iterate | Needs software engineering ownership end to end |

## Rule of thumb

**Choose Copilot Studio when** the agent is employee-facing inside
Microsoft 365 (Teams/SharePoint), the workflow is mostly
knowledge + standard enterprise actions (tickets, approvals, lookups),
speed and governance matter more than model control, and Power Platform
licensing/DLP already fit the organization. That is exactly this kit's
scenario: policy Q&A, IT tickets, escalation approval.

**Choose custom Azure-hosted when** you need pinned/specialized models,
strict data-residency or VNet isolation, high-volume cost control,
complex multi-step reasoning with custom evaluation, non-Microsoft
channels, or latency/streaming behavior the platform doesn't offer.

**Hybrid is common:** Copilot Studio as the conversational front door,
calling custom Azure-hosted services through custom connectors (this
repo's pattern) — keep business logic, data access, and auth enforcement
in the backend you control, and let Copilot Studio handle channel,
sign-in, and orchestration. If requirements outgrow it, the same backend
actions become tools for a custom agent without rewriting integrations.

## Questions to ask before deciding

1. Where do users already work — Teams/SharePoint, or a custom app?
2. What data may the agent touch, and must answers be security-trimmed
   per signed-in user?
3. Expected volume: messages/day and cost per conversation under each model?
4. Any residency, private-networking, or model-pinning requirements?
5. Who owns it after launch — makers/IT, or an engineering team with
   on-call and CI/CD?
6. What does the exit path look like if the choice needs to change in a year?
