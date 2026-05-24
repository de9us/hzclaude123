from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import NotFoundError
from app.models import Priority, Task
from app.repositories.tasks import TaskRepository
from app.schemas import TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._tasks = TaskRepository(session)

    async def list_tasks(
        self,
        owner_id: int,
        *,
        done: bool | None,
        priority: Priority | None,
        limit: int,
        offset: int,
    ) -> tuple[Sequence[Task], int]:
        return await self._tasks.list_for_user(
            owner_id, done=done, priority=priority, limit=limit, offset=offset
        )

    async def create_task(self, owner_id: int, data: TaskCreate) -> Task:
        task = Task(owner_id=owner_id, **data.model_dump())
        task = await self._tasks.add(task)
        await self._session.commit()
        return task

    async def update_task(self, owner_id: int, task_id: int, data: TaskUpdate) -> Task:
        task = await self._tasks.get_for_user(owner_id, task_id)
        if task is None:
            raise NotFoundError(f"Task #{task_id} not found")

        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(task, field, value)

        await self._session.commit()
        await self._session.refresh(task)
        return task

    async def delete_task(self, owner_id: int, task_id: int) -> None:
        task = await self._tasks.get_for_user(owner_id, task_id)
        if task is None:
            raise NotFoundError(f"Task #{task_id} not found")
        await self._tasks.delete(task)
        await self._session.commit()
