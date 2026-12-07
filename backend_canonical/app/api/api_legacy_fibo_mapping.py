from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.engine import Connection

from ..db.conn.conn_pg import get_pg_async_conn
from ..schemas.sch_legacy_fibo_mapping import MappingInput
from ..services import ser_legacy_fibo_mapping as service
from ..services.errors import MappingNotFoundError, MappingValidationError
from ..services.ser_fibo_vocabulary import fibo_vocabulary
from ..services.ser_legacy_sources import build_sources

legacyFiboRouter = APIRouter(
    prefix="/legacy-fibo-mapping", tags=["Legacy to FIBO Mapping"]
)


@legacyFiboRouter.get("/targets")
def list_fibo_targets():
    return fibo_vocabulary()


@legacyFiboRouter.get("/sources")
def list_legacy_sources():
    return build_sources()


@legacyFiboRouter.get("/mappings")
def list_mappings(conn: Connection = Depends(get_pg_async_conn)):
    return service.list_mappings(conn)


@legacyFiboRouter.post("/mappings")
def create_mapping(mapping: MappingInput, conn: Connection = Depends(get_pg_async_conn)):
    try:
        return service.create_mapping(conn, mapping)
    except MappingValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@legacyFiboRouter.put("/mappings/{mapping_id}")
def update_mapping(
    mapping_id: int, mapping: MappingInput, conn: Connection = Depends(get_pg_async_conn)
):
    try:
        return service.update_mapping(conn, mapping_id, mapping)
    except MappingValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except MappingNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@legacyFiboRouter.delete("/mappings/{mapping_id}")
def delete_mapping(mapping_id: int, conn: Connection = Depends(get_pg_async_conn)):
    try:
        service.delete_mapping(conn, mapping_id)
    except MappingNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return {"deleted": True}
