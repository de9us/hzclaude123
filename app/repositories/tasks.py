from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Priority, Task


class TaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def _base_query(self, owner_id: int) -> Select[tuple[Task]]:
        return select(Task).where(Task.owner_id == owner_id)

    async def list_for_user(
        self,
        owner_id: int,
        *,
        done: bool | None = None,
        priority: Priority | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[Sequence[Task], int]:
        query = self._base_query(owner_id)
        if done is not None:
            query = query.where(Task.done == done)
        if priority is not None:
            query = query.where(Task.priority == priority)

        count_query = select(func.count()).select_from(query.subquery())
        total = (await self._session.execute(count_query)).scalar_one()

        page_query = query.order_by(Task.done, Task.id.desc()).limit(limit).offset(offset)
        items = (await self._session.execute(page_query)).scalars().all()
        return items, total

    async def get_for_user(self, owner_id: int, task_id: int) -> Task | None:
        query = self._base_query(owner_id).where(Task.id == task_id)
        return (await self._session.execute(query)).scalar_one_or_none()

    async def add(self, task: Task) -> Task:
        self._session.add(task)
        await self._session.flush()
        await self._session.refresh(task)
        return task

    async def delete(self, task: Task) -> None:
        await self._session.delete(task)
