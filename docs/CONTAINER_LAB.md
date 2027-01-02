# Multi-decoy container lab

The Compose stack runs three read-only synthetic HTTP decoys: web, identity and files. All services share an internal-only Docker network with no published host ports.

## Start
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
```

## Create the sample lab
The seed-7 manifest assigns stable IDs to the three decoy targets:
- `asset-000`: web
- `asset-002`: identity
- `asset-003`: files

Create the lab record inside the API container:
```bash
docker compose exec api python -c "from honeytrap import store; from honeytrap.core import build_lab; store.save_lab('compose-lab', build_lab(7, 8))"
```
Set the same lab ID for each decoy and recreate the services:
```bash
HONEYTRAP_LAB_ID=compose-lab docker compose up -d --force-recreate
```
PowerShell:
```powershell
$env:HONEYTRAP_LAB_ID="compose-lab"
docker compose up -d --force-recreate
```

## Synthetic service routes
- Web decoy: `/`, `/status`, `/health`
- Identity decoy: `/login`, `/mfa`, `/health`
- Files decoy: `/documents`, `/share`, `/health`

Each service emits JSON telemetry and forwards it to the API over the internal network. The API accepts only events marked synthetic, from `container-decoy`, and associated with an asset ID in the lab manifest. Events are persisted in SQLite and available from `GET /v1/labs/{lab_id}/events`.

If forwarding fails, the decoy still returns its synthetic response and writes `forwarded: false` to stdout. There is no retry queue yet.

## Security controls
- Internal-only Docker network; no host port mappings.
- Profile-specific fixed routes; no credential collection, command execution or proxying.
- Non-root containers, read-only root filesystems, dropped capabilities and no-new-privileges.
- CPU, memory and PID limits.
- Two-second telemetry request timeout.
- API schema validation and per-lab asset allow-list.

This is a development containment baseline, not a hardened production sandbox. Docker daemon access remains privileged. The global kill switch is process-local. The decoy-to-lab mapping uses a deterministic example manifest and should be expanded into generated orchestration before broader experiments. Independent containment tests remain required.
