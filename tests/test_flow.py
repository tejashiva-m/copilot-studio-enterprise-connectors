import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_flow_json_parses_with_approval_and_notifications():
    flow = json.loads(
        (ROOT / "flows" / "ticket-escalation-approval.flow.json").read_text()
    )
    definition = flow["definition"]
    assert "manual" in definition["triggers"]
    actions = definition["actions"]
    assert "Start_and_wait_for_an_approval" in actions
    condition = actions["Condition_approved"]
    assert "Notify_requester_approved" in condition["actions"]
    assert "Post_to_IT_channel" in condition["actions"]
    assert "Notify_requester_rejected" in condition["else"]["actions"]
    assert "Respond_to_agent" in actions
