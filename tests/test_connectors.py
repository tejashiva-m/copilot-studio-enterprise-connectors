import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONNECTOR_FILES = sorted((ROOT / "connectors").glob("*.json"))


def _load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text())


def test_two_connectors_present_and_swagger2():
    assert len(CONNECTOR_FILES) == 2
    for path in CONNECTOR_FILES:
        spec = _load(path)
        assert spec["swagger"] == "2.0"
        assert spec["paths"]
        assert "oauth2" in spec["securityDefinitions"]
        assert "YOUR-BACKEND" in spec["host"]  # placeholder clearly marked


def test_connector_actions_and_visibility():
    operation_ids = set()
    for path in CONNECTOR_FILES:
        spec = _load(path)
        for operations in spec["paths"].values():
            for operation in operations.values():
                operation_ids.add(operation["operationId"])
                assert operation["x-ms-visibility"] == "important"
                assert operation["summary"]
                assert operation["description"]
    assert operation_ids == {
        "SearchKnowledge",
        "GetPolicyDocument",
        "CreateTicket",
        "GetTicketStatus",
        "ListMyTickets",
    }


def test_every_connector_path_exists_in_backend(client):
    backend_paths = set(client.get("/openapi.json").json()["paths"].keys())
    for path in CONNECTOR_FILES:
        spec = _load(path)
        for connector_path in spec["paths"]:
            # Normalize {param} names before comparing shapes.
            normalized = re.sub(r"\{[^}]+\}", "{}", connector_path)
            backend_normalized = {
                re.sub(r"\{[^}]+\}", "{}", p) for p in backend_paths
            }
            assert normalized in backend_normalized, (
                f"{connector_path} from {path.name} has no backend route"
            )
