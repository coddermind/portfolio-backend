"""Minimal WAHA (WhatsApp HTTP API) client.

WAHA is an unofficial WhatsApp Web automation gateway. It is configured
only through backend environment variables and is never exposed to the
browser:

- WAHA_BASE_URL   e.g. https://waha.example.com
- WAHA_API_KEY    WAHA api key (sent as X-Api-Key)
- WAHA_SESSION    session name, default "default"

If WAHA_BASE_URL is missing every call reports "not configured" instead
of raising, so the admin UI can show a graceful setup state.
"""

import base64
import json
import os
import urllib.error
import urllib.request

from core.models import LeadSettings, normalize_phone


class WahaError(Exception):
    pass


def waha_config() -> dict:
    """Admin dashboard settings win; env vars are bootstrap fallback."""
    try:
        saved = LeadSettings.load()
        db_url, db_key, db_session = saved.waha_base_url.strip(), saved.get_waha_api_key(), saved.waha_session.strip()
    except Exception:
        db_url = db_key = db_session = ""
    return {
        "base_url": (db_url or os.getenv("WAHA_BASE_URL", "")).strip().rstrip("/"),
        "api_key": (db_key or os.getenv("WAHA_API_KEY", "")).strip(),
        "session": (db_session or os.getenv("WAHA_SESSION", "default")).strip() or "default",
        "source": "dashboard" if db_url else ("environment" if os.getenv("WAHA_BASE_URL", "").strip() else "none"),
        "api_key_source": "dashboard" if db_key else ("environment" if os.getenv("WAHA_API_KEY", "").strip() else "none"),
    }


def waha_configured() -> bool:
    return bool(waha_config()["base_url"])


def _request(method: str, path: str, payload: dict | None = None, timeout: int = 15):
    cfg = waha_config()
    if not cfg["base_url"]:
        raise WahaError("WAHA is not configured. Add the WAHA URL and API key in WhatsApp Leads settings.")
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if cfg["api_key"]:
        headers["X-Api-Key"] = cfg["api_key"]
    request = urllib.request.Request(
        cfg["base_url"] + path, data=data, headers=headers, method=method
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
            content_type = response.headers.get("Content-Type", "")
            return response.status, content_type, body
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise WahaError(f"WAHA returned HTTP {exc.code}: {body}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise WahaError(f"Could not reach WAHA: {exc}") from exc


def _request_json(method: str, path: str, payload: dict | None = None, timeout: int = 15):
    _status, _content_type, body = _request(method, path, payload, timeout=timeout)
    if not body:
        return {}
    try:
        return json.loads(body.decode("utf-8", errors="replace"))
    except json.JSONDecodeError:
        return {"raw": body.decode("utf-8", errors="replace")[:500]}


def waha_status() -> dict:
    """Session status for the admin panel. Never raises."""
    cfg = waha_config()
    result = {
        "configured": bool(cfg["base_url"]),
        "session": cfg["session"],
        "status": "not_configured" if not cfg["base_url"] else "unknown",
        "me": None,
        "qr_data_url": None,
        "error": "", "base_url": cfg["base_url"], "source": cfg["source"], "api_key_set": bool(cfg["api_key"]), "api_key_source": cfg["api_key_source"],
    }
    if not cfg["base_url"]:
        result["error"] = "WAHA is not configured. Fill the connection settings on this page and save."
        return result
    try:
        session = _request_json("GET", f"/api/sessions/{cfg['session']}")
        if isinstance(session, dict):
            result["status"] = str(session.get("status") or "unknown")
            me = session.get("me")
            if isinstance(me, dict):
                result["me"] = {
                    "id": me.get("id"),
                    "pushName": me.get("pushName"),
                }
    except WahaError as exc:
        result["status"] = "unreachable"
        result["error"] = str(exc)
        return result

    # When the session is waiting for a scan, fetch the QR as an image so
    # the admin can link the number without opening the WAHA dashboard.
    if result["status"].upper() in {"SCAN_QR_CODE", "STARTING"}:
        try:
            _status, content_type, body = _request(
                "GET", f"/api/{cfg['session']}/auth/qr?format=image", timeout=10
            )
            if body and "image" in content_type:
                encoded = base64.b64encode(body).decode()
                result["qr_data_url"] = f"data:{content_type.split(';')[0]};base64,{encoded}"
        except WahaError:
            pass
    return result


def waha_send_text(phone: str, text: str) -> dict:
    """Send one WhatsApp text. Raises WahaError on any failure."""
    cfg = waha_config()
    digits = normalize_phone(phone)
    if len(digits) < 7:
        raise WahaError("Lead phone number is missing or too short for WhatsApp.")
    if not text.strip():
        raise WahaError("Message text is empty.")
    payload = {
        "session": cfg["session"],
        "chatId": f"{digits}@c.us",
        "text": text,
    }
    response = _request_json("POST", "/api/sendText", payload, timeout=30)
    return response if isinstance(response, dict) else {"response": response}


def waha_session_action(action: str) -> dict:
    cfg = waha_config()
    session = cfg["session"]
    if action == "start":
        try:
            return _request_json("POST", f"/api/sessions/{session}/start", {})
        except WahaError:
            return _request_json("POST", "/api/sessions/start", {"name": session})
    if action == "restart":
        return _request_json("POST", f"/api/sessions/{session}/restart", {})
    if action == "stop":
        return _request_json("POST", f"/api/sessions/{session}/stop", {})
    raise WahaError("Unknown session action.")
