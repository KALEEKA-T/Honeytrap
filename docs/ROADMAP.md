# HONEYTRAP Delivery Roadmap

## Phase 0 — Baseline and safety (current)
- [x] Preserve the existing main branch.
- [x] Create an isolated rebuild branch.
- [ ] Finalise architecture, threat model, event schema, and acceptance criteria.
- [ ] Add contribution, licence, and secret-handling policy.

Exit gate: reviewed architecture and documented trust boundaries.

## Phase 1 — Reliable sensor and ingestion
- [ ] Pin a supported Cowrie version and build a reproducible isolated runtime.
- [ ] Define versioned event schemas and representative synthetic fixtures.
- [ ] Implement authenticated FastAPI ingestion with payload limits.
- [ ] Implement PostgreSQL persistence, migrations, and idempotency.
- [ ] Implement shipper retry/backoff and quarantine handling.
- [ ] Add unit and integration tests, including duplicate and outage scenarios.

Exit gate: one sensor event is captured, delivered, stored exactly once, and retrievable after service restart.

## Phase 2 — Analyst API and dashboard
- [ ] Implement read-only event search with pagination and bounded filters.
- [ ] Add event timeline, source summary, command activity, and sensor health views.
- [ ] Add analyst authentication, role separation, and audit events.
- [ ] Add accessibility, loading, empty, and error states.

Exit gate: an analyst can investigate stored events without direct database access.

## Phase 3 — Enrichment and intelligence quality
- [ ] Add optional IP/ASN/geo enrichment with provider provenance.
- [ ] Add indicator normalisation and deduplication.
- [ ] Show confidence, freshness, and enrichment failures.
- [ ] Keep original evidence immutable and distinguish observations from inferences.

Exit gate: every enrichment result is traceable to a provider and retrieval time.

## Phase 4 — Multi-sensor operations
- [ ] Add sensor registration, scoped credentials, rotation, and revocation.
- [ ] Add sensor heartbeat and health monitoring.
- [ ] Add deployment profiles and safe network policies.
- [ ] Test intermittent connectivity and replay/recovery behaviour.

Exit gate: multiple isolated sensors can deliver telemetry securely without cross-sensor credential sharing.

## Phase 5 — Production hardening
- [ ] TLS, secrets management, least privilege, and security headers.
- [ ] Structured logs, metrics, alerting, and operational dashboards.
- [ ] Automated backup and verified restore procedure.
- [ ] Dependency/container scanning and CI quality gates.
- [ ] Load, resilience, and security testing.
- [ ] Deployment, rollback, incident response, and retention runbooks.

Exit gate: release candidate passes documented reliability and security tests.

## Definition of done
A feature is not complete because a page exists. It must have implementation, tests, failure handling, documentation, security review, and a reproducible verification result. Never publish demo metrics as real-world attack telemetry.
