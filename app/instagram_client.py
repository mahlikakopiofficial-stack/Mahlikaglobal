import asyncio
from pathlib import Path
from urllib.parse import quote
import httpx
from PIL import Image
from .config import settings
from .instagram_tokens import get_instagram_access_token

def _required_settings():
    if not get_instagram_access_token():
        raise RuntimeError("Instagram access token is not configured.")
    if not settings.instagram_user_id:
        raise RuntimeError("Instagram professional account ID is not configured.")
    base = settings.public_media_base_url.rstrip("/")
    if not base.startswith("https://"):
        raise RuntimeError("PUBLIC_MEDIA_BASE_URL must be a public HTTPS address before Instagram can fetch post images.")
    return base

async def instagram_profile():
    if not settings.instagram_access_token:
        raise RuntimeError("Instagram access token is not configured.")
    url = f"https://graph.instagram.com/{settings.instagram_graph_version}/me"
    async with httpx.AsyncClient(timeout=25) as client:
        response = await client.get(url, params={"fields": "user_id,username"},
                                    headers={"Authorization": f"Bearer {get_instagram_access_token()}"})
        data = response.json()
        if response.is_error:
            message = data.get("error", {}).get("message", "Instagram profile check failed.")
            raise RuntimeError(message)
        return data

def make_public_jpeg(image_path):
    source = Path(image_path)
    target = source.with_suffix(".jpg")
    with Image.open(source) as image:
        image.convert("RGB").save(target, "JPEG", quality=88, optimize=True, progressive=True)
    return target

async def publish_instagram_image(image_path, caption):
    base = _required_settings()
    image_file = make_public_jpeg(image_path)
    image_url = base + "/media/" + quote(image_file.name)
    headers = {"Authorization": f"Bearer {get_instagram_access_token()}"}
    root = f"https://graph.instagram.com/{settings.instagram_graph_version}"
    async with httpx.AsyncClient(timeout=45) as client:
        create = await client.post(f"{root}/{settings.instagram_user_id}/media",
                                   data={"image_url": image_url, "caption": caption},
                                   headers=headers)
        created_data = create.json()
        if create.is_error or not created_data.get("id"):
            message = created_data.get("error", {}).get("message", "Instagram media container could not be created.")
            raise RuntimeError(message)
        container_id = created_data["id"]
        ready = False
        for _ in range(60):
            status_response = await client.get(f"{root}/{container_id}",
                                               params={"fields": "status_code,status"},
                                               headers=headers)
            status_data = status_response.json()
            if status_response.is_error:
                message = status_data.get("error", {}).get("message", "Instagram media status could not be checked.")
                raise RuntimeError(message)
            status = status_data.get("status_code", "")
            if status == "FINISHED":
                ready = True
                break
            if status in {"ERROR", "EXPIRED"}:
                raise RuntimeError(status_data.get("status", f"Instagram media processing ended with {status}."))
            await asyncio.sleep(5)
        if not ready:
            raise RuntimeError("Instagram media processing did not finish within five minutes.")
        publish = await client.post(f"{root}/{settings.instagram_user_id}/media_publish",
                                    data={"creation_id": container_id}, headers=headers)
        result = publish.json()
        if publish.is_error or not result.get("id"):
            message = result.get("error", {}).get("message", "Instagram did not confirm the post.")
            raise RuntimeError(message)
        return {"media_id": result["id"], "image_url": image_url}
