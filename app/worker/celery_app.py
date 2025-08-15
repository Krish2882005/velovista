import multiprocessing

from celery import Celery

from app.core.config import settings

multiprocessing.set_start_method("spawn", force=True)

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.worker.tasks"],
)

celery_app.conf.update(
    task_track_started=True,
)
