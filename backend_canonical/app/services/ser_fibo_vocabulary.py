import json
from pathlib import Path
from functools import lru_cache
from importlib.resources import files
from app.sql_lineage_parser import PROJECT_ROOT, load_sql_lineage, parse_sql_lineage


LOAN_MODEL_PATH = PROJECT_ROOT / "fibo" / "loan" / "neo4j_importer_model.json"

@lru_cache(maxsize=1)
def _load(mtime_ns: int) -> dict[str, list[dict[str, str]]]:
    model = json.loads(LOAN_MODEL_PATH.read_text(encoding="utf-8"))
    schema = model["dataModel"]["graphSchemaRepresentation"]["graphSchema"]
    return {
        "classes": [
            {"name": item["token"], "description": item.get("description", "")}
            for item in schema.get("nodeLabels", [])
        ],
        "properties": [
            {
                "name": f"{item['token']}.{prop['token']}",
                "domain": item["token"],
                "description": prop.get("description", ""),
            }
            for item in schema.get("nodeLabels", [])
            for prop in item.get("properties", [])
        ],
        "relationships": [
            {"name": item["token"], "description": item.get("description", "")}
            for item in schema.get("relationshipTypes", [])
        ],
    }


def fibo_vocabulary() -> dict[str, list[dict[str, str]]]:
    """Cached; reloads automatically when the model file changes. Treat result as read-only."""
    return _load(LOAN_MODEL_PATH.stat().st_mtime_ns)