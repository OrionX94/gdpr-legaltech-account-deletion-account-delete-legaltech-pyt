"""Small envelope-aware HTTP client for the account deletion example."""

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc/v1", api_key: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        for attempt in range(3):
            request = urllib.request.Request(self.base_url + path, data=payload, headers=headers, method=method)
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    status = response.status
                    raw = response.read().decode("utf-8")
                    retry_after = response.headers.get("Retry-After")
            except urllib.error.HTTPError as response:
                status = response.code
                raw = response.read().decode("utf-8")
                retry_after = response.headers.get("Retry-After")
            except urllib.error.URLError as error:
                raise InfraiError("TRANSPORT_ERROR", str(error.reason), 0) from error
            envelope = json.loads(raw)
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_REJECTED"}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            if status == 429 and attempt < 2:
                delay = float(retry_after) if retry_after else 2**attempt
                time.sleep(delay)
                continue
            return envelope
        raise InfraiError("RATE_LIMITED", {"status": 429}, 429)

    def list_sessions(self, user_id: str) -> list[dict[str, Any]]:
        data = self.request("GET", f"/auth/session/list_for_user/{user_id}")
        return data.get("data", {}).get("sessions", [])

    def revoke_session(self, session_id: str) -> dict[str, Any]:
        return self.request("POST", f"/auth/session/revoke/{session_id}", {"session_id": session_id})

    def create_key(self, name: str) -> str:
        result = self.request("POST", "/account/keys/create", {"name": name, "idempotency_key": name})
        key = result.get("data", {}).get("key_secret")
        if not key:
            raise InfraiError("KEY_NOT_RETURNED", {"name": name}, 200)
        return key

    def revoke_key(self, key_id: str) -> dict[str, Any]:
        return self.request("DELETE", f"/account/keys/revoke/{key_id}")
