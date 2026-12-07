from __future__ import annotations

from typing import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.cypher_query import SavedCypherQuery


class SavedQueryRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> Sequence[SavedCypherQuery]:
        stmt = select(SavedCypherQuery).order_by(
            SavedCypherQuery.created_at.desc(), SavedCypherQuery.id.desc()
        )
        result = await self.session.scalars(stmt)
        return result.all()

    async def create(self, *, name: str, cypher: str) -> SavedCypherQuery:
        obj = SavedCypherQuery(name=name, cypher=cypher)
        self.session.add(obj)
        await self.session.flush()    # runs the INSERT, populates id
        await self.session.refresh(obj)  # loads server-default created_at
        return obj

    async def delete(self, query_id: int) -> bool:
        result = await self.session.execute(
            delete(SavedCypherQuery).where(SavedCypherQuery.id == query_id)
        )
        return result.rowcount == 1