# app/services/strava.py
import httpx
from authlib.integrations.starlette_client import OAuth

from app.core.config import settings

oauth = OAuth()

oauth.register(
    name="strava",
    client_id=str(settings.STRAVA_CLIENT_ID),
    client_secret=settings.STRAVA_CLIENT_SECRET,
    access_token_url="https://www.strava.com/api/v3/oauth/token",
    authorize_url="https://www.strava.com/oauth/authorize",
    api_base_url="https://www.strava.com/api/v3/",
    client_kwargs={
        "scope": settings.STRAVA_SCOPE,
        "token_endpoint_auth_method": "client_secret_post",
    },
)


async def get_strava_activities(
    user_token: dict, page: int = 1, per_page: int = 50
) -> list:
    headers = {"Authorization": f"Bearer {user_token['access_token']}"}
    params = {"page": page, "per_page": per_page}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{oauth.strava.api_base_url}athlete/activities",
            headers=headers,
            params=params,
        )
        response.raise_for_status()
        return response.json()


async def get_strava_activity_streams(user_token: dict, activity_id: int) -> dict:
    headers = {"Authorization": f"Bearer {user_token['access_token']}"}
    keys = "time,distance,velocity_smooth,altitude"
    params = {"keys": keys, "key_by_type": "true"}
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{oauth.strava.api_base_url}activities/{activity_id}/streams",
            headers=headers,
            params=params,
        )
        response.raise_for_status()
        return response.json()
