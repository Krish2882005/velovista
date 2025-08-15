from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.crud import crud_activity
from app.db.models import User
from app.db.session import get_db

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def read_dashboard_page(
    request: Request,
    current_user: User = Depends(deps.get_current_user_from_cookie_or_redirect),
):
    return templates.TemplateResponse(
        "dashboard.html", {"request": request, "user": current_user}
    )


@router.get("/{activity_id}/chart", response_class=HTMLResponse)
async def get_activity_detail_page(
    request: Request,
    activity_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user_from_cookie_or_redirect),
):
    activity = await crud_activity.get_activity_by_id_for_user(
        db, activity_id=activity_id, user_id=current_user.id
    )

    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    return templates.TemplateResponse(
        "activity_detail.html",
        {"request": request, "activity": activity, "user": current_user},
    )
