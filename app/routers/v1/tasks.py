from logging import getLogger

from fastapi import APIRouter, HTTPException
from starlette.requests import Request
from starlette.status import (
    HTTP_200_OK,
    HTTP_404_NOT_FOUND,
    HTTP_400_BAD_REQUEST,
    HTTP_422_UNPROCESSABLE_ENTITY,
)

from app.models.tasks import ResponseTasks, RequestTasks
from app.services.sorted_service import DepthFirstSearcher
from app.services.errors import (
    TaskNotFoundError,
    BuildNotFoundError,
    CyclicDependencyError,
)

logger = getLogger("build-system")

task_router = APIRouter(prefix="/tasks", tags=["tasks"])

@task_router.post(
    path="/",
    response_model=ResponseTasks,
    summary="Получить отсортированный список задач для билда",
    description=(
        "Принимает имя билда, возвращает список задач, "
        "отсортированных с учётом зависимостей. "
        "Обрабатывает ошибки: отсутствия билда, задачи или циклических зависимостей."
    ),
    responses={
        HTTP_200_OK: {"description": "Успешный ответ с отсортированными задачами"},
        HTTP_400_BAD_REQUEST: {"description": "Некорректный запрос"},
        HTTP_404_NOT_FOUND: {"description": "Билд или задачи не найдены"},
        HTTP_422_UNPROCESSABLE_ENTITY: {"description": "Ошибка валидации входных данных"},
    },
)
async def get_tasks_by_build(request: Request, body: RequestTasks) -> ResponseTasks:
    build_name = body.build_name
    logger.info(f"Receive build name: {build_name}")
    try:
        searching = DepthFirstSearcher(
            build_name=build_name,
            builds=request.app.state.builds_raw,
            tasks=request.app.state.tasks_raw,
        )
        found_tasks = searching.run()
        logger.info(f"Found this tasks: {found_tasks}")
        return ResponseTasks(tasks=found_tasks)
    except (TaskNotFoundError, BuildNotFoundError, CyclicDependencyError) as e:
        logger.exception(str(e))
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail=str(e))
