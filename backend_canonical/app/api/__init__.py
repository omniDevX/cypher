from fastapi import APIRouter

from .neo4j import rouAI
from .api_legacy_fibo_mapping import legacyFiboRouter
from .api_sql_lineage import sqlLineageRouter

rou = APIRouter()

rou.include_router(rouAI)
rou.include_router(legacyFiboRouter)
rou.include_router(sqlLineageRouter)
