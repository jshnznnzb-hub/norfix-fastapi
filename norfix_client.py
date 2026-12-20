"""NORFIX licensing client for FastAPI services — verifies end-user sessions.

Your own app talks to this service; this service talks to NORFIX. Keeps the app
secret server-side where it belongs.
"""

from __future__ import annotations

import hashlib
import json
import urllib.error
import urllib.request
from typing import Any, Optional


class NorfixError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


class NorfixClient:
    def __init__(self, base_url: str, app_name: str, owner_id: str, secret: str, version: str = "1.0"):
        self.base_url = base_url.rstrip("/")
        self.app_name = app_name
        self.owner_id = owner_id
        self.secret = secret
        self.version = version

    def _post(self, path: str, hwid: str = "", **fields: Any) -> dict:
        body = {
            "owner_id": self.owner_id,
            "secret": self.secret,
            "app_name": self.app_name,
            "version": self.version,
            "hwid": hwid,
            **{k: v for k, v in fields.items() if v},
        }
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            message = f"HTTP {exc.code}"
            try:
                detail = json.loads(exc.read().decode("utf-8")).get("detail")
                message = detail if isinstance(detail, str) else json.dumps(detail)
            except Exception:
                pass
            raise NorfixError(exc.code, message) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise NorfixError(0, f"Connection failed: {exc}") from exc
        return data if isinstance(data, dict) else {}

    def handshake(self) -> dict:
        return self._post("/api/client/handshake")

    def license_login(self, license_key: str, hwid: str = "") -> dict:
        return self._post("/api/client/login", hwid=hwid, license_key=license_key)

    def login(self, username: str, password: str, hwid: str = "") -> dict:
        return self._post("/api/client/login", hwid=hwid, username=username, password=password)

    def register(self, username: str, password: str, license_key: str = "", hwid: str = "") -> dict:
        return self._post("/api/client/register", hwid=hwid, username=username,
                          password=password, license_key=license_key)

    def session_check(self, username: str = "", license_key: str = "", hwid: str = "") -> dict:
        return self._post("/api/client/session-check", hwid=hwid,
                          username=username, license_key=license_key)

    def log(self, message: str, username: str = "", license_key: str = "") -> dict:
        return self._post("/api/client/log", message=message,
                          username=username, license_key=license_key)


def remote_hwid(identifier: str) -> str:
    """Hash whatever stable id your user's client supplies — never store it raw."""
    return hashlib.sha256(identifier.strip().lower().encode("utf-8")).hexdigest()
