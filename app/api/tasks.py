from fastapi import APIRouter, Query, status

from app.dependencies import CurrentUserDep, SessionDep
from app.models import Priority
from app.schemas import TaskCreate, TaskListResponse, TaskRead, TaskUpdate
from app.services.tasks import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    user: CurrentUserDep,
    session: SessionDep,
    done: bool | None = Query(default=None),
    priority: Priority | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> TaskListResponse:
    items, total = await TaskService(session).list_tasks(
        user.id, done=done, priority=priority, limit=limit, offset=offset
    )
    return TaskListResponse(
        items=[TaskRead.model_validate(t) for t in items],
        total=total,
    )


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreate,
    user: CurrentUserDep,
    session: SessionDep,
) -> TaskRead:
    task = await TaskService(session).create_task(user.id, payload)
    return TaskRead.model_validate(task)


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    payload: TaskUpdate,
    user: CurrentUserDep,
    session: SessionDep,
) -> TaskRead:
    task = await TaskService(session).update_task(user.id, task_id, payload)
    return TaskRead.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    user: CurrentUserDep,
    session: SessionDep,
) -> None:
    await TaskService(session).delete_task(user.id, task_id)
