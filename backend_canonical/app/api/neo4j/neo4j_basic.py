from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.conn.conn_fibo_graph import FiboGraphConnector
from app.db.conn.conn_pg import get_pg_async_session
from app.db.repo.repo_cypher_query import SavedQueryRepo
from app.schemas.sch_cypher_query import DeleteResult, SavedQueryCreate, SavedQueryOut
from app.services.ser_cypher_query import SavedQueryService

neo4jRou = APIRouter()
neo4jconn = FiboGraphConnector()


class CypherRequest(BaseModel):
    cypher: str
    parameters: dict[str, Any] = Field(default_factory=dict)


# ---- dependency wiring ----
def get_saved_query_service(
    session: AsyncSession = Depends(get_pg_async_session),
) -> SavedQueryService:
    return SavedQueryService(SavedQueryRepo(session))


# ---- routes ----
@neo4jRou.post("/query")
def run_cypher(request: CypherRequest):
    return neo4jconn.run(request.cypher, request.parameters)


@neo4jRou.get("/saved-queries", response_model=list[SavedQueryOut])
async def list_saved_queries(
    svc: SavedQueryService = Depends(get_saved_query_service),
):
    return await svc.list_queries()


@neo4jRou.post("/saved-queries", response_model=SavedQueryOut, status_code=201)
async def save_query(
    body: SavedQueryCreate,
    svc: SavedQueryService = Depends(get_saved_query_service),
):
    try:
        return await svc.save_query(body)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@neo4jRou.delete("/saved-queries/{query_id}", response_model=DeleteResult)
async def delete_saved_query(
    query_id: int,
    svc: SavedQueryService = Depends(get_saved_query_service),
):
    return DeleteResult(deleted=await svc.delete_query(query_id))