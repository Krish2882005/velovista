import logging
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.security import encrypt_token
from app.db.models import User

logger = logging.getLogger(__name__)


async def get_user_by_id(db: AsyncSession, *, id: int) -> User | None:
    result = await db.execute(select(User).filter(User.id == id))
    return result.scalars().first()


async def get_user_by_strava_id(db: AsyncSession, *, strava_id: int) -> User | None:
    result = await db.execute(select(User).filter(User.strava_id == strava_id))
    return result.scalars().first()


async def upsert_user(db: AsyncSession, *, user_in: dict[str, Any]) -> User:
    token_data = user_in.get("token", {})
    athlete_data = user_in.get("athlete", {})
    strava_id = athlete_data.get("id")
    if not strava_id:
        raise ValueError("strava_id not found in user data")
    db_user = await get_user_by_strava_id(db=db, strava_id=strava_id)
    update_data = {
        "access_token": encrypt_token(token_data["access_token"]),
        "refresh_token": encrypt_token(token_data["refresh_token"]),
        "expires_at": token_data["expires_at"],
        "firstname": athlete_data.get("firstname"),
        "lastname": athlete_data.get("lastname"),
        "profile_picture_url": athlete_data.get("profile"),
    }
    if db_user:
        logger.info(f"Updating existing user: {strava_id}")
        for field, value in update_data.items():
            setattr(db_user, field, value)
    else:
        logger.info(f"Creating new user: {strava_id}")
        db_user = User(strava_id=strava_id, **update_data)
        db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user
