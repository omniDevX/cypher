Senior Full-Stack Engineer (Knowledge Graph Platform)

You will build the application layer of a *knowledge graph platform* for a Tier-1 North American bank's data governance team. The platform turns legacy SQL code into business-readable *lineage*, links data elements and critical data elements (CDEs) to an industry ontology (FIBO), and lets business, data governance and technical users explore, enrich and govern that knowledge through a web app, chat and APIs for AI agents.

You will own both sides of the application: the backend services and pipelines, and the front end users work in. Every edit made in the UI has to flow through governed backend pipelines, so strong software engineering matters as much as AI experience.

Responsibilities
• Design and build Python backend services and REST/Fast APIs, including event-driven pipelines that react to UI edits (re-validation, re-indexing, impact analysis).





* UI edits are handled synchronously; there is no queue, background worker, webhook, message broker, or out-of-process event pipeline.
* Re-indexing is not explicitly implemented.
* Impact analysis is limited to unresolved lineage/mappings; there is no downstream dependency or blast-radius analysis workflow.
* No meaningful automated test suite or CI/CD configuration was found.
* No production SSO, viewer/editor/steward/admin RBAC enforcement, or edit audit trail was found.
* Container/deployment manifests were not found.




• Build a responsive React and TypeScript front end, following the client's existing UI standards.

• Model and query graph data in Neo4j (Cypher), working with the knowledge graph architect on schema, constraints and performance.

• Integrate LLM services through an approved, model-agnostic gateway: prompt orchestration, structured outputs, guardrails and evaluation hooks.
• Implement SSO integration, role-based access (viewer, editor, steward, admin) and audit logging.
• Write tests, set up CI/CD, and deploy to on-premises environments through the client's release process.
• Work in a small cross-functional squad with data engineers, a KG architect and the client's governance stakeholders; demo regularly and turn feedback into working software.

Must have
• 6+ years of professional software engineering, with at least 3 years building full-stack production applications.
• Strong Python backend skills (FastAPI): API design, async processing, background jobs and workflow logic.
• Strong React and TypeScript, including complex forms, data grids, file upload and state management.
• Hands-on experience integrating LLMs into applications: prompt design, structured or JSON outputs, retrieval, and handling non-deterministic outputs safely.
• Solid engineering practice: clean architecture, automated testing, code review, Git, CI/CD and containerisation (Docker; Kubernetes a plus).
• Experience shipping software into regulated or enterprise environments with SSO, access control and audit requirements.

Nice to have
• Neo4j or another graph database (Cypher, graph data modelling).
• MCP servers, agent frameworks (LangGraph or similar) or tool-calling APIs.
• Data governance, metadata management, lineage or data catalogue tools.
• Familiarity with ontologies (OWL, SHACL, FIBO) or semantic web tooling.
• Experience with relational databases (Oracle or PostgreSQL) and SQL.
• SQL parsing or static code analysis.
• Azure AI services; on-premises or VDI-based delivery.
• Banking or capital markets domain exposure.




Proposed plan
The best fit is the existing mapping workflow: the UI saves a mapping, then directly calls the graph-sync endpoint. That’s a synchronous pipeline today, visible in LegacyFiboMapping.tsx. I’d make that workflow asynchronous and Kafka-backed.

Add local Kafka infrastructure. Configure a local Kafka broker in KRaft mode and add a Python producer/consumer dependency. I didn’t find container orchestration files in the repo, so this would include a minimal local-dev setup.

Add a PostgreSQL outbox. When mapping create, update, or delete succeeds in legacy_fibo_mapping.py, write a mapping.changed event in the same database transaction. The API should not publish directly to Kafka; the outbox prevents losing an event if the database commits but Kafka is unavailable.

Publish outbox events to Kafka. A separate publisher process sends pending events to one governance topic, keyed by source reference. It marks an event published only after Kafka acknowledges it. Delivery is at-least-once, so duplicates are expected and handled safely.

Process events in a worker. A Kafka consumer reloads the latest mapping state, revalidates it, and calls the existing lineage-to-Neo4j sync logic in sql_lineage.py. Then it records job status and errors in PostgreSQL. Replaying a failed event must be safe; use deterministic, idempotent graph updates.

Update the UI for async work. Remove its direct sync call after save/delete. Have the API return a job/event ID, then let the UI poll a job-status endpoint and show processing, success, or failure. Keep the existing manual sync endpoint for recovery/admin use.

Test reliability, not just the happy path. Cover transaction rollback, duplicate delivery, retries, stale events, worker restart, and Neo4j failure. Start with a local Kafka integration test; keep unit tests for event processing and API behavior.

I’d keep re-indexing and deeper impact analysis out of the first implementation unless you can identify a concrete index or dependency graph the app should update. First establish reliable edit → validate → Neo4j-sync processing; then add separate Kafka consumer groups for additional downstream work. This avoids claiming the current mapping sync already provides those capabilities.