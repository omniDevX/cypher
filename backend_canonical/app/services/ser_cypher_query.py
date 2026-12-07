from __future__ import annotations

from app.db.repo.repo_cypher_query import SavedQueryRepo
from app.schemas.sch_cypher_query import SavedQueryCreate, SavedQueryOut


class SavedQueryService:
    def __init__(self, repo: SavedQueryRepo) -> None:
        self.repo = repo

    async def list_queries(self) -> list[SavedQueryOut]:
        rows = await self.repo.list_all()
        return [SavedQueryOut.model_validate(r) for r in rows]

    async def save_query(self, payload: SavedQueryCreate) -> SavedQueryOut:
        name = payload.name.strip()
        cypher = payload.cypher.strip()
        if not name or not cypher:
            raise ValueError("name and cypher must not be empty")
        row = await self.repo.create(name=name, cypher=cypher)
        return SavedQueryOut.model_validate(row)

    async def delete_query(self, query_id: int) -> bool:
        return await self.repo.delete(query_id)