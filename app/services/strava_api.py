import logging
import time
from typing import Any

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import decrypt_token, encrypt_token
from app.db.models import User
from app.services.strava_oauth import get_oauth_client

logger = logging.getLogger(__name__)


async def _refresh_strava_token(user: User, db: AsyncSession) -> dict[str, Any]:
    logger.info(f"Refreshing Strava token for user {user.strava_id}")
    oauth = get_oauth_client()
    decrypted_refresh_token = decrypt_token(user.refresh_token)

    token_data = {
        "client_id": settings.STRAVA_CLIENT_ID,
        "client_secret": settings.STRAVA_CLIENT_SECRET,
        "grant_type": "refresh_token",
        "refresh_token": decrypted_refresh_token,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(oauth.strava.access_token_url, data=token_data)
        response.raise_for_status()
        new_token_info = response.json()

    user.access_token = encrypt_token(new_token_info["access_token"])
    user.refresh_token = encrypt_token(new_token_info["refresh_token"])
    user.expires_at = new_token_info["expires_at"]

    db.add(user)
    await db.commit()
    await db.refresh(user)

    logger.info(f"Successfully refreshed token for user {user.strava_id}")
    return new_token_info


async def get_strava_client(user: User, db: AsyncSession) -> httpx.AsyncClient:
    if user.expires_at < (time.time() + 60):
        await _refresh_strava_token(user, db)

    decrypted_access_token = decrypt_token(user.access_token)
    headers = {"Authorization": f"Bearer {decrypted_access_token}"}

    oauth = get_oauth_client()
    return httpx.AsyncClient(base_url=oauth.strava.api_base_url, headers=headers)


async def get_strava_activities(
    client: httpx.AsyncClient, page: int = 1, per_page: int = 50
) -> list[dict[str, Any]]:
    params = {"page": page, "per_page": per_page}
    response = await client.get("athlete/activities", params=params)
    response.raise_for_status()
    return response.json()


async def get_strava_activity_streams(
    client: httpx.AsyncClient, activity_strava_id: int
) -> dict[str, Any]:
    keys = "time,distance,velocity_smooth,altitude"
    params = {"keys": keys, "key_by_type": "true"}
    response = await client.get(
        f"activities/{activity_strava_id}/streams", params=params
    )
    response.raise_for_status()
    return response.json()
