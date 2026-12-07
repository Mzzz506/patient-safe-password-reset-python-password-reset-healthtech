"""Small, typed Infrai boundary for the reset workflow."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"Infrai request rejected: {code}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class ResetRequest:
    email: str


@dataclass(frozen=True)
class ResetMessage:
    to: str
    subject: str
    body: str


Transport = Callable[[Request], tuple[int, dict[str, str], bytes]]


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc/v1", transport: Transport | None = None):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")
        self.transport = transport or self._send

    def _send(self, request: Request) -> tuple[int, dict[str, str], bytes]:
        try:
            with urlopen(request, timeout=15) as response:
                return response.status, dict(response.headers), response.read()
        except HTTPError as error:
            return error.code, dict(error.headers), error.read()
        except URLError as error:
            raise RuntimeError(f"Infrai transport failed: {error.reason}") from error

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        for attempt in range(3):
            status, headers, raw = self.transport(request)
            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                if status == 429 and attempt < 2:
                    delay = float(headers.get("Retry-After", 2**attempt))
                    time.sleep(delay)
                    continue
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, status)
            return envelope
        raise RuntimeError("Infrai request did not complete")

    def request_password_reset(self, request: ResetRequest) -> dict[str, Any]:
        return self._post("/auth/password/reset_request", {"email": request.email})

    def send_reset_message(self, message: ResetMessage) -> dict[str, Any]:
        return self._post("/email/send", {"to": message.to, "subject": message.subject, "body": message.body})
