import datetime

from pydantic import BaseModel, Field, computed_field


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenPayload(BaseModel):
    sub: str


class UserBase(BaseModel):
    strava_id: int
    firstname: str | None = None
    lastname: str | None = None
    profile_picture_url: str | None = None


class UserInDB(UserBase):
    id: int

    class Config:
        from_attributes = True


class ActivityBase(BaseModel):
    strava_id: int = Field(..., alias="id")
    name: str
    distance: float | None = None
    moving_time: int | None = None
    total_elevation_gain: float | None = None
    activity_type: str | None = Field(None, alias="type")
    start_date: datetime.datetime | None = None
    average_speed: float | None = None

    class Config:
        populate_by_name = True


class Activity(BaseModel):
    id: int
    name: str
    distance: float | None = None
    moving_time: int | None = None
    total_elevation_gain: float | None = None
    activity_type: str | None = None
    start_date: datetime.datetime | None = None
    average_speed: float | None = None
    stream_status: str

    class Config:
        from_attributes = True


class ActivityStreamData(BaseModel):
    time: int | None
    distance: float | None
    velocity: float | None
    altitude: float | None

    class Config:
        from_attributes = True


class ActivityDetail(Activity):
    streams: list[ActivityStreamData] = []

    @computed_field
    @property
    def time_stream(self) -> list[int]:
        return [s.time for s in self.streams if s.time is not None]

    @computed_field
    @property
    def distance_stream(self) -> list[float]:
        return [s.distance for s in self.streams if s.distance is not None]

    @computed_field
    @property
    def velocity_stream(self) -> list[float]:
        return [s.velocity for s in self.streams if s.velocity is not None]

    @computed_field
    @property
    def altitude_stream(self) -> list[float]:
        return [s.altitude for s in self.streams if s.altitude is not None]


class TaskStatus(BaseModel):
    task_id: str
    status: str
