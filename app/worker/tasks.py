import asyncio
import logging

import httpx

from app.crud import crud_activity, crud_user
from app.db.session import get_worker_db_session
from app.services.strava_api import get_strava_activity_streams, get_strava_client
from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True)
def fetch_ride_details_task(self, activity_id: int, user_id: int):
    logger.info(
        f"START: Fetching details for activity_id {activity_id} for user {user_id}"
    )

    async def _fetch_and_save():
        async with get_worker_db_session() as db:
            try:
                user = await crud_user.get_user_by_id(db, id=user_id)
                if not user:
                    return {"status": "Failed", "error": "User not found"}

                activity = await crud_activity.get_activity_by_id_for_user(
                    db, activity_id=activity_id, user_id=user.id
                )
                if not activity:
                    return {"status": "Failed", "error": "Activity not found"}

                client = await get_strava_client(user=user, db=db)
                streams = await get_strava_activity_streams(client, activity.strava_id)

                await crud_activity.add_activity_streams(
                    db, activity_id=activity.id, streams_data=streams
                )

                activity.stream_status = "available"
                await db.commit()

                logger.info(f"SUCCESS: Saved streams for activity {activity.strava_id}")
                return {"status": "Success"}

            except httpx.HTTPStatusError as e:
                if e.response.status_code == 404 and activity:
                    activity.stream_status = "not_available"
                    await db.commit()
                return {"status": "Not Available", "error": str(e)}
            except Exception as e:
                logger.error(
                    f"FAIL: Error fetching streams for activity {activity_id}: {e}",
                    exc_info=True,
                )
                return {"status": "Failed", "error": str(e)}

    return asyncio.run(_fetch_and_save())
