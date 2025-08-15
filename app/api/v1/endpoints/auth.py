import logging

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token
from app.crud import crud_user
from app.db.session import get_db
from app.services.strava_oauth import get_oauth_client

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/login")
async def login_via_strava(request: Request):
    oauth = get_oauth_client()
    redirect_uri = f"{settings.SERVER_HOST}/api/v1/auth/callback"
    return await oauth.strava.authorize_redirect(request, redirect_uri)


@router.get("/auth/callback")
async def auth_callback(request: Request, db: AsyncSession = Depends(get_db)):
    oauth = get_oauth_client()
    try:
        token = await oauth.strava.authorize_access_token(request)
        resp = await oauth.strava.get("athlete", token=token)
        resp.raise_for_status()
        athlete_data = resp.json()

        user_data_to_save = {"token": token, "athlete": athlete_data}
        db_user = await crud_user.upsert_user(db=db, user_in=user_data_to_save)

        jwt_token = create_access_token(data={"sub": str(db_user.id)})

        response = RedirectResponse(url="/dashboard")

        response.set_cookie(
            key="access_token",
            value=jwt_token,
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
        return response

    except Exception as e:
        logger.error(f"Authentication callback failed: {e}", exc_info=True)
        return RedirectResponse(url="/login-error")


@router.get("/logout")
async def logout(response: Response):
    redirect_response = RedirectResponse(url="/", status_code=302)
    redirect_response.delete_cookie("access_token")
    return redirect_response
