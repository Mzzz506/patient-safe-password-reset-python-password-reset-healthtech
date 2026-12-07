"""Patient-safe forgot-password workflow and runnable entry point."""

from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from .infrai_client import InfraiClient, ResetMessage, ResetRequest
except ImportError:
    from infrai_client import InfraiClient, ResetMessage, ResetRequest


@dataclass(frozen=True)
class PasswordResetOutcome:
    email: str
    message_id: str


def patient_safe_message(email: str, reset_url: str) -> ResetMessage:
    body = f"A password reset was requested for {email}. Use this link to continue: {reset_url}"
    return ResetMessage(to=email, subject="Password reset requested", body=body)


def start_password_reset(client: InfraiClient, email: str, reset_url: str) -> PasswordResetOutcome:
    client.request_password_reset(ResetRequest(email=email))
    sent = client.send_reset_message(patient_safe_message(email, reset_url))
    return PasswordResetOutcome(email=email, message_id=str(sent["data"]["message_id"]))


if __name__ == "__main__":
    patient_email = os.environ["PATIENT_EMAIL"]
    result = start_password_reset(InfraiClient(), patient_email, "https://app.example/reset")
    print(f"reset message sent: {result.message_id}")
