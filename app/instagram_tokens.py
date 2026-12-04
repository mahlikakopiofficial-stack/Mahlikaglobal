import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import httpx
from .config import settings

def _now():
    return datetime.now(timezone.utc)

def _read_state():
    path = Path(settings.instagram_token_file)
    if path.exists():
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
            if state.get("access_token"):
                return state
        except (OSError, ValueError, TypeError):
            pass
    token = settings.instagram_access_token.strip()
    if not token:
        return {}
    now = _now()
    state = {
        "access_token": token,
        "first_seen_at": now.isoformat(),
        "expires_at": None,
        "last_refresh_attempt_at": None
    }
    _write_state(state)
    return state

def _write_state(state):
    path = Path(settings.instagram_token_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temp.replace(path)

def get_instagram_access_token():
    state = _read_state()
    return state.get("access_token", "")

def instagram_token_status():
    state = _read_state()
    if not state:
        return {"connected": False, "status": "not_configured"}
    expires_at = state.get("expires_at")
    expires = datetime.fromisoformat(expires_at) if expires_at else None
    first_seen = datetime.fromisoformat(state["first_seen_at"])
    return {
        "connected": True,
        "status": "active" if not expires or expires > _now() else "expired",
        "expires_at": expires.isoformat() if expires else None,
        "days_remaining": max((expires - _now()).days, 0) if expires else None,
        "first_seen_at": first_seen.isoformat(),
        "refresh_available_after": (first_seen + timedelta(hours=24)).isoformat() if not expires else None,
        "note": "Token value is never returned by this endpoint."
    }

async def refresh_instagram_access_token(force=False):
    state = _read_state()
    token = state.get("access_token", "")
    if not token:
        return {"connected": False, "refreshed": False, "reason": "Instagram token is not configured."}
    now = _now()
    expires = datetime.fromisoformat(state["expires_at"]) if state.get("expires_at") else None
    first_seen = datetime.fromisoformat(state["first_seen_at"])
    last_attempt = datetime.fromisoformat(state["last_refresh_attempt_at"]) if state.get("last_refresh_attempt_at") else None

    if expires and expires - now > timedelta(days=14) and not force:
        return {"connected": True, "refreshed": False, "reason": "Token still has more than 14 days remaining."}
    if not expires and now - first_seen < timedelta(hours=24):
        return {"connected": True, "refreshed": False, "reason": "Waiting until the long-lived token is at least 24 hours old."}
    if last_attempt and now - last_attempt < timedelta(hours=12) and not force:
        return {"connected": True, "refreshed": False, "reason": "A refresh was attempted within the last 12 hours."}

    state["last_refresh_attempt_at"] = now.isoformat()
    _write_state(state)
    url = "https://graph.instagram.com/refresh_access_token"
    async with httpx.AsyncClient(timeout=25) as client:
        response = await client.get(url, params={"grant_type": "ig_refresh_token", "access_token": token})
        try:
            data = response.json()
        except ValueError:
            data = {}
        if response.is_error or not data.get("access_token"):
            message = data.get("error", {}).get("message", "Meta did not return a refreshed Instagram token.")
            return {"connected": True, "refreshed": False, "reason": message[:240]}
    lifetime = int(data.get("expires_in", 0))
    if lifetime <= 0:
        return {"connected": True, "refreshed": False, "reason": "Meta returned no valid token expiry."}
    state.update({
        "access_token": data["access_token"],
        "token_type": data.get("token_type", "bearer"),
        "expires_in": lifetime,
        "expires_at": (_now() + timedelta(seconds=lifetime)).isoformat(),
        "last_refreshed_at": _now().isoformat()
    })
    _write_state(state)
    return {"connected": True, "refreshed": True, "days_remaining": lifetime // 86400}
