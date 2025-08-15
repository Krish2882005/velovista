from typing import Any

from sqlalchemy import desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.api.v1.schemas import ActivityBase
from app.db.models import Activity, ActivityStream, User


async def get_activity_by_id_for_user(
    db: AsyncSession, *, activity_id: int, user_id: int
) -> Activity | None:
    result = await db.execute(
        select(Activity)
        .options(selectinload(Activity.streams))
        .filter(Activity.id == activity_id, Activity.user_id == user_id)
    )
    return result.scalars().first()


async def get_activities_by_user(
    db: AsyncSession, *, user_id: int, limit: int = 50
) -> list[Activity]:
    result = await db.execute(
        select(Activity)
        .filter(Activity.user_id == user_id)
        .order_by(desc(Activity.start_date))
        .limit(limit)
    )
    return list(result.scalars().all())


async def upsert_activities(db: AsyncSession, *, activities_in: list[dict], user: User):
    strava_ids_in = {act["id"] for act in activities_in}

    result = await db.execute(
        select(Activity.strava_id).filter(
            Activity.strava_id.in_(strava_ids_in), Activity.user_id == user.id
        )
    )
    existing_strava_ids = {row[0] for row in result}

    activities_to_add: list[Activity] = []
    for activity_data in activities_in:
        activity_schema = ActivityBase.model_validate(activity_data)
        if activity_schema.strava_id not in existing_strava_ids:
            new_activity = Activity(
                **activity_schema.model_dump(exclude_unset=True), user_id=user.id
            )
            activities_to_add.append(new_activity)

    if activities_to_add:
        db.add_all(activities_to_add)
        await db.commit()


async def add_activity_streams(
    db: AsyncSession, *, activity_id: int, streams_data: dict[str, Any]
):
    time_data = streams_data.get("time", {}).get("data", [])
    distance_data = streams_data.get("distance", {}).get("data", [])
    velocity_data = streams_data.get("velocity_smooth", {}).get("data", [])
    altitude_data = streams_data.get("altitude", {}).get("data", [])

    num_points = len(time_data)
    if any(
        len(arr) != num_points for arr in [distance_data, velocity_data, altitude_data]
    ):
        return

    if stream_objects := [
        ActivityStream(
            activity_id=activity_id,
            time=time_data[i],
            distance=distance_data[i],
            velocity=velocity_data[i],
            altitude=altitude_data[i],
        )
        for i in range(num_points)
    ]:
        db.add_all(stream_objects)
        await db.commit()
