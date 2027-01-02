# HONEYTRAP
## Distributed Honeypot & Threat Intelligence Platform

HONEYTRAP is an open-source defensive security platform for deploying isolated honeypot sensors, collecting attacker interactions, transforming events into structured telemetry, and analysing threat activity from a central control plane.

> **Project status:** Architecture baseline in progress. The repository does not yet contain a production-ready implementation. Features are only considered complete when implemented, tested, documented, and verified.

## Goals
- Deploy repeatable, isolated honeypot sensors.
- Collect and validate structured events from multiple sensors.
- Preserve raw evidence while normalising events for analysis.
- Enrich indicators with provenance and timestamps.
- Provide a secure API and analyst dashboard.
- Operate reliably with health checks, retries, bounded queues, observability, backups, and documented recovery.
- Make safe-by-default deployment and data handling central design requirements.

## Initial architecture
Cowrie sensors → event shipper → ingestion API → durable event store → enrichment workers → analyst API → dashboard.

The first milestone uses one Cowrie sensor and a local development stack. Multi-sensor orchestration and external enrichment are added only after the single-node pipeline is reliable.

See [Architecture](docs/ARCHITECTURE.md), [Roadmap](docs/ROADMAP.md), and [Security model](docs/SECURITY.md).

## Proposed technology baseline
- Sensor: Cowrie (isolated container/VM)
- Backend: Python 3.12+, FastAPI, Pydantic
- Storage: PostgreSQL for structured events and metadata
- Dashboard: React + TypeScript
- Local orchestration: Docker Compose
- Quality: pytest, Ruff, mypy, dependency and container scanning, GitHub Actions

Technology choices are baseline proposals and will be validated with a working vertical slice before being treated as fixed.

## Safety principles
Honeypots must run in a dedicated, restricted environment. Never expose the host, internal services, personal credentials, or production data. Do not use real credentials in decoys. Default to minimal outbound network access, least privilege, secret management, and explicit retention.

## Development
The project is being rebuilt in stages. Start with the architecture and roadmap documents; implementation instructions will be added alongside tested code.

## License
License selection is pending. Do not assume reuse rights until a license is added.
