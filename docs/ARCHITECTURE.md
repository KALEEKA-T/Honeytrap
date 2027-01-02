# HONEYTRAP Architecture Baseline

## 1. Purpose
Build a defensive platform that captures activity against deliberately deployed decoy services and turns the resulting telemetry into traceable, searchable threat intelligence. The first release is a dependable single-sensor vertical slice, not a premature distributed system.

## 2. Logical components
1. **Sensor runtime:** Cowrie runs in a dedicated container or VM with non-root identity, resource limits, read-only filesystem where practical, and no access to host credentials or internal networks.
2. **Event shipper:** tails Cowrie JSON logs, tracks offsets, retries delivery, and never silently drops events.
3. **Ingestion API:** FastAPI validates schema, authenticates sensor identity, applies request/body limits, assigns an ingestion ID, and persists events idempotently.
4. **Event store:** PostgreSQL stores normalised event fields, sensor metadata, timestamps, schema version, and provenance. Raw event retention is configurable and access-controlled.
5. **Enrichment worker:** performs bounded asynchronous enrichment. Every derived field records provider, retrieval time, and confidence. External lookups are optional and disabled by default.
6. **Analyst API:** read-only endpoints provide filtered event search, aggregate metrics, sensor health, and indicator context.
7. **Dashboard:** React/TypeScript presents event timelines, source IPs, usernames, command activity, event categories, sensor health, and enrichment provenance.
8. **Operations layer:** health/readiness probes, structured logs, metrics, backups, migration management, and recovery runbooks.

## 3. Event lifecycle
Captured → Shipped → Validated → Persisted → Enriched (optional) → Queried.

- Each event carries a stable event ID, sensor ID, event timestamp, ingestion timestamp, schema version, event type, and source metadata where available.
- Ingestion is idempotent; retrying the same event must not create duplicates.
- Preserve source timestamps and record ingestion time separately.
- Invalid events are rejected with safe diagnostics and counted.
- Enrichment failures must not block event persistence or analyst access to the original event.

## 4. Trust boundaries
- Sensor network is untrusted by design.
- Ingestion is the only permitted sensor-to-control-plane path.
- Database and internal services are never exposed to the public internet.
- Dashboard users authenticate independently of sensor identities.
- Secrets are injected at runtime and excluded from source control and logs.
- Administrative operations are separated from analyst read-only access.

## 5. Reliability requirements
- Health and readiness endpoints distinguish process health from dependency readiness.
- Bounded request sizes, timeouts, retry with exponential backoff and jitter, and quarantine handling.
- Database migrations are versioned and tested.
- Backups are automated and restore-tested.
- Graceful shutdown drains in-flight work.
- Metrics include accepted/rejected/duplicate events, retry depth, processing latency, sensor heartbeat age, and dependency health.
- Define explicit retention and storage limits to prevent unbounded growth.

## 6. Security requirements
- Never deploy a honeypot on a personal workstation or network segment containing sensitive devices.
- Use a dedicated isolated VM/VPC and restrictive firewall rules.
- Deny outbound traffic by default; allow only documented destinations when operationally necessary.
- Do not provide attacker sessions with real host access, real credentials, or unrestricted internet access.
- Redact secrets and minimise personal data.
- Apply authentication, authorisation, rate limiting, audit logging, and TLS at trust boundaries.
- Treat all captured attacker-controlled strings as hostile input; escape output and parameterise database queries.

## 7. First vertical slice
The first acceptance target is one local Cowrie sensor producing a documented event that is shipped, authenticated, validated, stored once, retrieved through a protected API, and displayed in the dashboard. Automated tests must cover schema validation, authentication, duplicate delivery, retry behaviour, and persistence failure.

## 8. Explicit non-goals for the first milestone
- Public multi-tenant SaaS.
- Automatic offensive actions or retaliation.
- Unrestricted outbound access from honeypots.
- Claims of real-time global threat coverage without measured evidence.
- AI-generated threat conclusions without source evidence and confidence.
