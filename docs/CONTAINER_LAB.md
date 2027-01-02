# Container-backed synthetic decoy and telemetry

The Compose stack contains an API service and a read-only synthetic HTTP decoy. Both are attached to an internal-only Docker network. Neither publishes a host port.

## Start
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
docker compose -f compose.yaml logs -f web-decoy
```
Stop with `docker compose -f compose.yaml down`. The named `honeytrap-data` volume retains the SQLite database.

## Lab binding
The decoy forwards events only when `HONEYTRAP_LAB_ID` is set. Create a lab via the API from a peer attached to `deception-lab`, then restart Compose with that ID:
```bash
HONEYTRAP_LAB_ID=<lab-id> docker compose -f compose.yaml up -d
```
PowerShell:
```powershell
$env:HONEYTRAP_LAB_ID="<lab-id>"
docker compose -f compose.yaml up -d
```
The lab manifest must include `asset-000`, which is the configured decoy asset identifier.

## Telemetry path
1. A request reaches one of the decoy's fixed read-only routes.
2. The decoy creates a bounded JSON event.
3. It posts the event to the API over the internal Docker network with a two-second timeout.
4. The API validates the schema, synthetic marker, source and asset membership.
5. Accepted events are stored in SQLite and can be retrieved from `GET /v1/labs/{lab_id}/events`.

If forwarding fails, the decoy still serves its synthetic response and records `forwarded: false` in stdout. It does not retry or queue events yet.

## Security controls
- No host port mappings; network is marked `internal: true`.
- Fixed read-only routes; no credential collection or command execution.
- No outbound proxy or external URL handling.
- Non-root containers, read-only root filesystems, dropped capabilities and no-new-privileges.
- CPU, memory and PID limits.
- Event payload validation and lab asset allow-list.

This is a development containment baseline, not a hardened production sandbox. Docker daemon access remains privileged. The telemetry adapter is currently one decoy and one configured lab per Compose deployment. The API kill switch is process-local. Independent adversarial containment tests remain required.
