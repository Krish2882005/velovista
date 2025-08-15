import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.api.v1.endpoints import activities, auth, dashboard, tasks
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="VeloVista",
    description="Your Ride's Highlights — No Helmet Required",
    version="0.1.0",
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

BASE_DIR = Path(__file__).resolve().parent

_static_dir = BASE_DIR / "static"
_template_dir = BASE_DIR / "templates"

if not _static_dir.exists():
    alt_static = BASE_DIR.parent / "static"
    if alt_static.exists():
        _static_dir = alt_static

if not _template_dir.exists():
    alt_templates = BASE_DIR.parent / "templates"
    if alt_templates.exists():
        _template_dir = alt_templates

if not _static_dir.exists():
    raise RuntimeError(
        f"Static directory not found. Checked: {_static_dir!s} and {(BASE_DIR.parent / 'static')!s}"
    )

if not _template_dir.exists():
    raise RuntimeError(
        f"Templates directory not found. Checked: {_template_dir!s} and {(BASE_DIR.parent / 'templates')!s}"
    )

app.mount("/static", StaticFiles(directory=str(_static_dir)), name="static")
templates = Jinja2Templates(directory=str(_template_dir))


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception for request {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500, content={"detail": "An unexpected server error occurred."}
    )


app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(activities.router, prefix="/api/v1/activities", tags=["Activities"])
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["Tasks"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard Pages"])


@app.get("/", response_class=HTMLResponse, tags=["Pages"])
async def root(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/login-error", response_class=HTMLResponse, tags=["Pages"])
async def login_error(request: Request):
    return templates.TemplateResponse("login_error.html", {"request": request})
