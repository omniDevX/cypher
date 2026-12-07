from typing import Any

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    MetaData,
    Table,
    Text,
    delete,
    func,
    insert,
    select,
    update,
)
from sqlalchemy.engine import Connection

metadata = MetaData()

legacy_fibo_mapping_table = Table(
    "legacy_fibo_mappings",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("source_ref", Text, nullable=False),
    Column("source_kind", Text, nullable=False),
    Column("source_table", Text, nullable=False),
    Column("source_field", Text),
    Column("graph_element", Text, nullable=False),
    Column("fibo_target_kind", Text, nullable=False),
    Column("fibo_iri", Text),
    Column("fibo_label", Text, nullable=False),
    Column("rationale", Text, nullable=False, server_default=""),
    Column("is_cde", Boolean, nullable=False, server_default="false"),
    Column("cde_definition", Text),
    Column("review_status", Text, nullable=False, server_default="draft"),
    Column("created_at", DateTime(timezone=True), server_default=func.now()),
    Column("updated_at", DateTime(timezone=True), server_default=func.now()),
)
T = legacy_fibo_mapping_table


def list_all(conn: Connection) -> list[dict[str, Any]]:
    stmt = select(T).order_by(
        T.c.source_table, T.c.source_field.asc().nulls_first(), T.c.id
    )
    return [dict(row) for row in conn.execute(stmt).mappings()]


def insert_one(conn: Connection, values: dict[str, Any]) -> dict[str, Any]:
    row = conn.execute(insert(T).values(**values).returning(T)).mappings().one()
    return dict(row)


def update_one(
    conn: Connection, mapping_id: int, values: dict[str, Any]
) -> dict[str, Any] | None:
    stmt = (
        update(T)
        .where(T.c.id == mapping_id)
        .values(**values, updated_at=func.now())
        .returning(T)
    )
    row = conn.execute(stmt).mappings().first()
    return dict(row) if row else None


def delete_one(conn: Connection, mapping_id: int) -> bool:
    return conn.execute(delete(T).where(T.c.id == mapping_id)).rowcount == 1
