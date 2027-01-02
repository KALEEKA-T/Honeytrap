# Container-backed synthetic decoy and telemetry

The Compose stack contains an API service and a read-only synthetic HTTP decoy. Both are attached to an internal-only Docker network. Neither publishes a host port.

## Start
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
```
Stop with `docker compose -f compose.yaml down`. The named `honeytrap-data` volume retains the SQLite database.

## Create and bind a lab
Create a synthetic lab record inside the API container:
```bash
docker compose exec api python -c "from honeytrap import store; from honeytrap.core import build_lab; store.save_lab('compose-lab', build_lab(7, 8))"
```
Recreate the decoy with that lab ID:
```bash
HONEYTRAP_LAB_ID=compose-lab docker compose up -d --force-recreate web-decoy
```
PowerShell:
```powershell
$env:HONEYTRAP_LAB_ID="compose-lab"
docker compose up -d --force-recreate web-decoy
```
The lab manifest must contain `asset-000`, the configured decoy asset ID.

## Telemetry path
1. A request reaches one of the decoy's fixed read-only routes.
2. The decoy creates a bounded JSON event.
3. It posts the event to the API over the internal Docker network with a two-second timeout.
4. The API validates schema, synthetic marker, source and asset membership.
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
