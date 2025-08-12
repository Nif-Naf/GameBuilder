from fastapi import APIRouter

from .tasks import task_router

v1_router = APIRouter(prefix="/v1")
v1_router.include_router(task_router)
