import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.api.v1 import schemas
from app.crud import crud_activity
from app.db.models import User
from app.db.session import get_db
from app.services.strava_api import get_strava_activities, get_strava_client
from app.worker.tasks import fetch_ride_details_task

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", response_model=list[schemas.Activity])
async def sync_and_list_activities(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user_from_cookie),
) -> list[schemas.Activity]:
    logger.info(f"Syncing activities for user ID {current_user.id}")
    client = await get_strava_client(user=current_user, db=db)
    strava_activities_data = await get_strava_activities(client)
    await crud_activity.upsert_activities(
        db, activities_in=strava_activities_data, user=current_user
    )
    return await crud_activity.get_activities_by_user(db, user_id=current_user.id)


@router.get("/{activity_id}/details", response_model=schemas.ActivityDetail)
async def get_activity_details(
    activity_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user_from_cookie),
):
    activity = await crud_activity.get_activity_by_id_for_user(
        db, activity_id=activity_id, user_id=current_user.id
    )
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return activity


@router.post("/{activity_id}/fetch-details", response_model=schemas.TaskStatus)
async def trigger_fetch_details(
    activity_id: int,
    current_user: User = Depends(deps.get_current_user_from_cookie),
) -> schemas.TaskStatus:
    logger.info(
        f"Enqueuing detail fetch for activity {activity_id} for user {current_user.id}"
    )
    task = fetch_ride_details_task.delay(activity_id, current_user.id)
    return schemas.TaskStatus(task_id=task.id, status="Task enqueued.")
