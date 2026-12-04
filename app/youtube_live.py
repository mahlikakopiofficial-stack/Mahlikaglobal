import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from .config import settings
from .youtube_client import YOUTUBE_SCOPES

def _youtube_client():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError("YouTube API libraries are missing. Run scripts/setup_windows.bat again.") from exc

    token_path = Path(settings.youtube_token_file)
    if not token_path.exists():
        raise RuntimeError("YouTube is not connected. Run scripts/connect_youtube.bat first.")
    credentials = Credentials.from_authorized_user_file(str(token_path), YOUTUBE_SCOPES)
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(credentials.to_json(), encoding="utf-8")
    if not credentials.valid:
        raise RuntimeError("YouTube authorization is not valid. Run scripts/connect_youtube.bat again.")
    return build("youtube", "v3", credentials=credentials, cache_discovery=False)

def _state_path():
    return Path(settings.youtube_live_state_file)

def _save_state(state):
    path = _state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    temp.replace(path)

def _load_state():
    path = _state_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

def prepare_live_session(title, description="", privacy_status="unlisted"):
    title = (title or "").strip()
    if not title:
        raise RuntimeError("A live broadcast title is required.")
    if privacy_status not in {"private", "unlisted", "public"}:
        raise RuntimeError("Privacy must be private, unlisted, or public.")
    if privacy_status == "public":
        raise RuntimeError("Public broadcasts are not enabled in this initial setup. Use Unlisted for testing.")

    youtube = _youtube_client()
    start_time = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat(timespec="seconds").replace("+00:00", "Z")
    broadcast = youtube.liveBroadcasts().insert(
        part="snippet,status,contentDetails",
        body={
            "snippet": {
                "title": title[:100],
                "description": (description or "")[:5000],
                "scheduledStartTime": start_time,
                "categoryId": "25"
            },
            "status": {"privacyStatus": privacy_status},
            "contentDetails": {
                "enableAutoStart": False,
                "enableAutoStop": False,
                "enableDvr": True,
                "recordFromStart": True
            }
        }
    ).execute()
    broadcast_id = broadcast.get("id")
    if not broadcast_id:
        raise RuntimeError("YouTube did not return a broadcast ID.")

    stream = None
    try:
        stream = youtube.liveStreams().insert(
            part="snippet,cdn,contentDetails",
            body={
                "snippet": {"title": (title[:86] + " - MAHLIKA stream")[:100]},
                "cdn": {
                    "ingestionType": "rtmp",
                    "resolution": "1080p",
                    "frameRate": "30fps"
                },
                "contentDetails": {"isReusable": True}
            }
        ).execute()
        stream_id = stream.get("id")
        ingestion = (stream.get("cdn") or {}).get("ingestionInfo") or {}
        stream_key = ingestion.get("streamName")
        server_url = ingestion.get("ingestionAddress")
        if not stream_id or not stream_key or not server_url:
            raise RuntimeError("YouTube did not return complete stream connection details.")
        youtube.liveBroadcasts().bind(
            part="id,contentDetails,status",
            id=broadcast_id,
            streamId=stream_id
        ).execute()
    except Exception:
        try:
            youtube.liveBroadcasts().delete(id=broadcast_id).execute()
        except Exception:
            pass
        if stream and stream.get("id"):
            try:
                youtube.liveStreams().delete(id=stream["id"]).execute()
            except Exception:
                pass
        raise

    state = {
        "broadcast_id": broadcast_id,
        "stream_id": stream_id,
        "title": title,
        "privacy_status": privacy_status,
        "scheduled_start_time": start_time,
        "video_url": "https://www.youtube.com/watch?v=" + broadcast_id,
        "ingestion_address": server_url,
        "stream_key": stream_key,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "state": "ready_for_encoder"
    }
    _save_state(state)
    return {
        "broadcast_id": broadcast_id,
        "video_url": state["video_url"],
        "scheduled_start_time": start_time,
        "privacy_status": privacy_status,
        "ingestion_address": server_url,
        "stream_key": stream_key,
        "warning": "Keep the stream key private. It gives control over the live input. The broadcast is not live yet; an encoder must send video before you can switch it live."
    }

def live_session_status():
    state = _load_state()
    if not state:
        return {"configured": False, "status": "no_live_session"}
    youtube = _youtube_client()
    broadcast_response = youtube.liveBroadcasts().list(
        part="id,snippet,status,contentDetails",
        id=state["broadcast_id"]
    ).execute()
    stream_response = youtube.liveStreams().list(
        part="id,status,cdn",
        id=state["stream_id"]
    ).execute()
    broadcasts = broadcast_response.get("items", [])
    streams = stream_response.get("items", [])
    if not broadcasts or not streams:
        return {"configured": True, "status": "not_found", "video_url": state.get("video_url")}
    broadcast, stream = broadcasts[0], streams[0]
    bstatus = (broadcast.get("status") or {}).get("lifeCycleStatus", "unknown")
    sstatus = (stream.get("status") or {}).get("streamStatus", "unknown")
    state["state"] = bstatus
    _save_state(state)
    return {
        "configured": True,
        "title": state.get("title"),
        "broadcast_status": bstatus,
        "stream_status": sstatus,
        "privacy_status": state.get("privacy_status"),
        "video_url": state.get("video_url"),
        "encoder_connected": sstatus == "active",
        "note": "The stream key is intentionally omitted from status responses."
    }

def go_live():
    state = _load_state()
    if not state:
        raise RuntimeError("Prepare a YouTube Live session first.")
    youtube = _youtube_client()
    stream_response = youtube.liveStreams().list(
        part="id,status",
        id=state["stream_id"]
    ).execute()
    streams = stream_response.get("items", [])
    if not streams:
        raise RuntimeError("The bound YouTube stream was not found.")
    stream_status = (streams[0].get("status") or {}).get("streamStatus")
    if stream_status != "active":
        raise RuntimeError("The encoder is not sending video yet. Connect the stream encoder and check the stream status first.")
    result = youtube.liveBroadcasts().transition(
        part="id,snippet,status",
        id=state["broadcast_id"],
        broadcastStatus="live"
    ).execute()
    state["state"] = (result.get("status") or {}).get("lifeCycleStatus", "live")
    _save_state(state)
    return {"status": state["state"], "video_url": state["video_url"]}

def end_live():
    state = _load_state()
    if not state:
        raise RuntimeError("There is no saved YouTube Live session.")
    youtube = _youtube_client()
    result = youtube.liveBroadcasts().transition(
        part="id,snippet,status",
        id=state["broadcast_id"],
        broadcastStatus="complete"
    ).execute()
    state["state"] = (result.get("status") or {}).get("lifeCycleStatus", "complete")
    _save_state(state)
    return {"status": state["state"], "video_url": state["video_url"]}
