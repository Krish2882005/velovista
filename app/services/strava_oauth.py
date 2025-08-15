from authlib.integrations.starlette_client import OAuth

from app.core.config import settings

oauth = None


def get_oauth_client() -> OAuth:
    global oauth
    if oauth is None:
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
    return oauth
