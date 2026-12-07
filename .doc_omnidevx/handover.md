## Handover for tomorrow

**Goal:** Add Kafka-backed processing for governance mapping edits. No Kafka changes have been implemented yet; we agreed on the approach and Aiven authentication choice.

**Where to start:** The current candidate flow is in `LegacyFiboMapping.tsx`: the UI saves/deletes a mapping, then directly requests a sync. The mapping CRUD endpoints are in `legacy_fibo_mapping.py`, and graph synchronization is in `sql_lineage.py`.

**Proposed design:** Write a PostgreSQL outbox event in the same transaction as each mapping change → publish it to Aiven Kafka → consume it in a worker to revalidate and sync Neo4j → record job status so the UI can show progress. Keep manual sync for recovery. Design for at-least-once delivery and idempotent graph updates.

**Aiven auth:** Use **SASL\_SSL**, with the mechanism Aiven provides (SCRAM-SHA-256 if available), plus the Aiven CA certificate. Keep credentials out of Git and use a secret manager for deployment.

**Existing code fix:** Earlier, the stale connector import and DB settings reference were corrected in `neo4j_basic.py`. FastAPI app creation was verified with dummy service settings.
