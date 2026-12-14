from integrations.dataverse_client import DataverseClient, build_odata_query
from integrations.graph_client import GraphClient
from integrations.sharepoint_client import SharePointClient


def test_graph_search_mock():
    result = GraphClient(mode="mock").search_sharepoint("PTO policy")
    hit = result["value"][0]["hitsContainers"][0]["hits"][0]
    assert hit["resource"]["name"].endswith(".docx")
    assert result["_mock"] is True


def test_graph_user_and_channel_message_mock():
    client = GraphClient(mode="mock")
    profile = client.get_user_profile("demo.user@example.com")
    assert profile["userPrincipalName"] == "demo.user@example.com"
    message = client.send_channel_message("team-1", "channel-1", "hello")
    assert message["channelIdentity"] == {"teamId": "team-1", "channelId": "channel-1"}


def test_sharepoint_mock_list_and_download():
    client = SharePointClient(mode="mock")
    docs = client.list_documents("site-1", "drive-1")
    assert len(docs["value"]) == 2
    content = client.download_document("site-1", "drive-1", "mock-item-1")
    assert b"mock document content" in content


def test_dataverse_mock_create_and_query():
    client = DataverseClient(mode="mock")
    created = client.create_record(
        "incidents", {"title": "New laptop request", "prioritycode": 3}
    )
    assert created["incidentid"]
    result = client.query_records(
        "incidents", select=["title", "prioritycode"], top=5
    )
    assert result["value"]
    assert set(result["value"][0].keys()) == {"title", "prioritycode"}


def test_odata_query_building():
    query = build_odata_query(
        select=["title", "prioritycode"],
        filter_expr="statecode eq 0",
        top=10,
        orderby="createdon desc",
    )
    assert "$select=title,prioritycode" in query
    assert "$filter=statecode eq 0" in query
    assert "$top=10" in query
    assert "$orderby=createdon desc" in query
