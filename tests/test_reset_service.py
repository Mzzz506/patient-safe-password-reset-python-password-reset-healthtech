import json

from src.infrai_client import InfraiClient
from src.reset_service import start_password_reset


def test_reset_message_contains_no_appointment_details():
    calls = []

    def transport(request):
        calls.append((request.method, request.full_url, json.loads(request.data)))
        if request.full_url.endswith("reset_request"):
            return 200, {}, b'{"ok":true,"data":{},"error":null,"metadata":{}}'
        return 200, {}, b'{"ok":true,"data":{"message_id":"msg_123"},"error":null,"metadata":{}}'

    client = InfraiClient(api_key="test-key", base_url="https://api.infrai.cc/v1", transport=transport)
    outcome = start_password_reset(client, "patient@example.com", "https://app.example/reset")

    assert outcome.message_id == "msg_123"
    assert calls[0][0] == "POST"
    assert calls[1][2]["to"] == "patient@example.com"
    assert "appointment" not in calls[1][2]["body"].lower()
    assert "diagnosis" not in calls[1][2]["body"].lower()
