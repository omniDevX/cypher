from ..sql_lineage_parser import load_sql_lineage


def build_sources() -> dict:
    source_file, _, queries = load_sql_lineage()
    elements = []
    for query in queries:
        query_id = str(query["queryId"])
        elements.append({
            "sourceRef": query["sourceRef"],
            "sourceKind": "entity",
            "sourceTable": query_id,
            "sourceField": None,
            "graphElement": str(query["name"]),
            "description": f"SQL result set from {', '.join(query['tables'])}; {len(query['outputs'])} output columns.",
            "fiboTargetKind": "class",
        })
        for clause in query["clauses"]:
            if clause["clauseKind"] != "join":
                continue
            names = [f"{c['table']}.{c['field']}" for c in clause["sourceColumns"]]
            elements.append({
                "sourceRef": clause["sourceRef"],
                "sourceKind": "relationship",
                "sourceTable": query_id,
                "sourceField": clause["sourceRef"],
                "graphElement": clause["expression"],
                "description": f"SQL join between {', '.join(names)}.",
                "fiboTargetKind": "relationship",
            })
        for output in query["outputs"]:
            names = [f"{c['table']}.{c['field']}" for c in output["sourceColumns"]]
            elements.append({
                "sourceRef": output["sourceRef"],
                "sourceKind": "field",
                "sourceTable": query_id,
                "sourceField": output["name"],
                "graphElement": output["name"],
                "description": (
                    f"{output['expressionKind'].capitalize()} output: {output['sqlExpression']}. "
                    f"Input columns: {', '.join(names) if names else 'none identified'}"
                ),
                "fiboTargetKind": "property",
                "semanticExample": f"{query['name']} · {output['expressionKind']} result column",
            })
    return {
        "sourceSystem": "Legacy SQL transformation outputs",
        "sourceFile": f"fibo/sql/{source_file}",
        "elements": elements,
    }