def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_search_knowledge_ranked(client, auth):
    resp = client.post(
        "/knowledge/search",
        json={"query": "How many PTO days do I get?"},
        headers=auth,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] >= 1
    assert body["results"][0]["id"] == "policy-pto"
    assert body["results"][0]["source"].startswith("SharePoint")


def test_search_no_match_returns_empty(client, auth):
    resp = client.post(
        "/knowledge/search", json={"query": "zzqqx nonexistent"}, headers=auth
    )
    assert resp.status_code == 200
    assert resp.json()["count"] == 0


def test_get_policy_document(client, auth):
    resp = client.get("/knowledge/policies/policy-mfa", headers=auth)
    assert resp.status_code == 200
    assert "multi-factor" in resp.json()["content"]


def test_get_policy_document_404(client, auth):
    resp = client.get("/knowledge/policies/policy-nope", headers=auth)
    assert resp.status_code == 404


def test_create_and_get_ticket(client, auth):
    resp = client.post(
        "/tickets",
        json={
            "title": "Laptop will not boot",
            "description": "Black screen after update.",
            "priority": "high",
            "requester_email": "demo.user@example.com",
        },
        headers=auth,
    )
    assert resp.status_code == 201
    ticket = resp.json()
    assert ticket["status"] == "open"
    assert ticket["ticket_id"].startswith("INC-")

    resp = client.get(f"/tickets/{ticket['ticket_id']}", headers=auth)
    assert resp.status_code == 200
    assert resp.json()["title"] == "Laptop will not boot"


def test_get_ticket_404(client, auth):
    resp = client.get("/tickets/INC-9999", headers=auth)
    assert resp.status_code == 404


def test_list_my_tickets(client, auth):
    resp = client.get(
        "/tickets", params={"requester_email": "demo.user@example.com"}, headers=auth
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] >= 2
    assert all(
        t["requester_email"] == "demo.user@example.com" for t in body["tickets"]
    )


def test_create_ticket_rejects_bad_priority(client, auth):
    resp = client.post(
        "/tickets",
        json={
            "title": "x",
            "description": "y",
            "priority": "urgent-ish",
            "requester_email": "demo.user@example.com",
        },
        headers=auth,
    )
    assert resp.status_code == 422
