# HONEYTRAP
## Adaptive Cyber Deception Research Platform

HONEYTRAP is a local-first research system for testing whether adaptive deception policies can outperform static decoys in controlled, synthetic enterprise environments.

### Implemented
- Deterministic synthetic enterprise topology generation.
- SQLite persistence for lab manifests and synthetic events.
- Repeatable synthetic scenario traces.
- Evidence-linked behavioural scoring and explainable policy proposals.
- Fail-closed decision checks for synthetic-lab scope and reversible actions.
- Per-lab stop and process-local global kill switch.
- Read-only synthetic HTTP decoy with fixed routes.
- Internal Docker network with no published host ports.
- Decoy-to-API telemetry forwarding into SQLite.
- Automated tests and GitHub Actions CI.

This is an early research prototype, not a production honeypot. It does not accept credentials, execute commands, proxy traffic, or contact external systems. Keep the API and decoy inside the isolated Docker network.

### Run the API and decoy
Requires Docker Engine and the Docker Compose plugin.
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
docker compose -f compose.yaml logs -f web-decoy
```
No service publishes a host port. The API and decoy communicate over an internal-only Docker network. To stop:
```bash
docker compose -f compose.yaml down
```
The SQLite database is kept in the named `honeytrap-data` volume.

### Create a lab and attach the decoy
Create a lab through a temporary peer container on the internal network, or run the API locally for development. The decoy requires `HONEYTRAP_LAB_ID` to be set to a lab ID whose manifest contains `asset-000`. Set it in the environment before starting Compose:
```bash
HONEYTRAP_LAB_ID=<lab-id> docker compose -f compose.yaml up -d
```
PowerShell:
```powershell
$env:HONEYTRAP_LAB_ID="<lab-id>"
docker compose -f compose.yaml up -d
```
The service forwards bounded JSON interaction records to `POST /v1/labs/{lab_id}/events`. Only events marked synthetic, from `container-decoy`, and targeting an asset in the lab manifest are accepted.

### API endpoints
- `POST /v1/labs` — create a synthetic lab.
- `POST /v1/labs/{lab_id}/events` — validate and persist decoy telemetry.
- `GET /v1/labs/{lab_id}/events` — replay stored events.
- `GET /v1/labs/{lab_id}/assessment` — calculate evidence-backed behavioural score.
- `POST /v1/labs/{lab_id}/decision` — return an advisory policy proposal and safety verdict.
- `POST /v1/labs/{lab_id}/stop` — stop a lab.
- `POST /v1/control/kill-switch` — stop further ingestion and approvals in this API process.

### Local Python development
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
uvicorn honeytrap.api:app --reload --host 127.0.0.1
```
Open http://127.0.0.1:8000/docs.

### Safety and limitations
The Compose network is marked internal and has no host port mappings. This is a useful containment baseline, not proof of a hardened sandbox. Docker daemon access remains privileged. The global kill switch is process-local. The decoy uses a configured lab ID and asset ID; this first telemetry adapter is single-decoy and not a distributed collector. No real network traffic should be directed at it. Do not deploy this prototype publicly.

### Research roadmap
1. Add multi-decoy topology orchestration and event replay controls.
2. Build a research console with evidence trails.
3. Measure adaptive policies against static baselines across repeatable trials.
4. Add independent infrastructure containment tests and a formal threat model.

## Research question
Can an autonomous deception policy adapt a synthetic enterprise environment to observed behaviour while remaining safe, explainable, and measurably more effective than a static baseline?
