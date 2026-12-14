# Power Automate flow — ticket escalation approval

`ticket-escalation-approval.flow.json` is an export-style Power Automate
flow definition for the workflow a Copilot Studio agent would trigger when
a user asks to escalate a high/critical IT ticket:

1. **Trigger** — Power Apps / agent action trigger with ticket inputs
   (`ticket_id`, `title`, `priority`, `requester_email`, `reason`).
2. **Approval** — "Start and wait for an approval" (Approvals connector)
   assigned to the IT operations lead, with ticket context in the details.
3. **If approved** — email the requester (Office 365 Outlook connector)
   and post to the IT Teams channel (Microsoft Teams connector).
4. **If rejected** — email the requester with the approver's comments.
5. **Respond** — return the outcome to the agent so it can relay it.

## Demo limits

This flow has **not been imported into any tenant**. Connection references
(`shared_approvals`, `shared_office365`, `shared_teams`), the approver
address, and the Teams `groupId`/`channelId` are placeholders.

## Import steps (in a real tenant)

1. Power Automate portal → **My flows → Import → Import Package (Legacy)**,
   or recreate the flow in the designer from this definition (the JSON
   mirrors the designer steps 1:1, which is often cleaner than package
   import across environments).
2. Create/select connections for Approvals, Office 365 Outlook, and
   Microsoft Teams when prompted.
3. Replace `it-ops-lead@example.com`, `REPLACE-WITH-TEAM-ID`, and
   `REPLACE-WITH-CHANNEL-ID` with real values.
4. In Copilot Studio, add the flow as an **action** on the agent
   (Actions → Add an action → Power Automate flow), map the agent's
   collected variables to the flow inputs, and describe the action so the
   orchestrator knows when to call it ("Use when the user asks to escalate
   an existing high or critical ticket").
5. Test in the Copilot Studio test pane with a test ticket, approve the
   request in Teams/Outlook, and confirm the requester email, channel
   post, and agent response all arrive.
6. For ALM, put the flow and the agent in the same **solution** and move
   them between dev/test/prod environments with connection references and
   environment variables instead of hard-coded IDs.
