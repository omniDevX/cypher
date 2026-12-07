from typing import Any

from sqlalchemy.engine import Connection

from ..repositories import repo_legacy_fibo_mapping as repo
from ..schemas.sch_legacy_fibo_mapping import MappingInput
from ..sql_lineage_parser import load_sql_lineage
from .errors import MappingNotFoundError, MappingValidationError
from .ser_fibo_vocabulary import fibo_vocabulary

_VOCAB_KEY = {"class": "classes", "property": "properties", "relationship": "relationships"}


def _valid_sources() -> dict[str, tuple]:
    _, _, queries = load_sql_lineage()
    sources: dict[str, tuple] = {q["sourceRef"]: ("entity", q["queryId"], None) for q in queries}
    for q in queries:
        for output in q["outputs"]:
            sources[output["sourceRef"]] = ("field", q["queryId"], output["name"])
        for clause in q["clauses"]:
            if clause["clauseKind"] == "join":
                sources[clause["sourceRef"]] = ("relationship", q["queryId"], clause["sourceRef"])
    return sources


def validate_mapping(mapping: MappingInput) -> None:
    valid_labels = {i["name"] for i in fibo_vocabulary()[_VOCAB_KEY[mapping.fibo_target_kind]]}
    if mapping.fibo_label not in valid_labels:
        raise MappingValidationError(
            f"Choose a {mapping.fibo_target_kind} label from the current loan graph vocabulary"
        )
    actual = (mapping.source_kind, mapping.source_table, mapping.source_field)
    if _valid_sources().get(mapping.source_ref) != actual:
        raise MappingValidationError("Choose a query or output column from the current fibo/sql/sql.sql source")


def list_mappings(conn: Connection) -> list[dict[str, Any]]:
    return repo.list_all(conn)


def create_mapping(conn: Connection, mapping: MappingInput) -> dict[str, Any]:
    validate_mapping(mapping)
    return repo.insert_one(conn, mapping.model_dump())


def update_mapping(conn: Connection, mapping_id: int, mapping: MappingInput) -> dict[str, Any]:
    validate_mapping(mapping)
    row = repo.update_one(conn, mapping_id, mapping.model_dump())
    if row is None:
        raise MappingNotFoundError("Mapping not found")
    return row


def delete_mapping(conn: Connection, mapping_id: int) -> None:
    if not repo.delete_one(conn, mapping_id):
        raise MappingNotFoundError("Mapping not found")