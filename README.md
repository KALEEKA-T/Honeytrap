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
Requires Docker Engine and Docker Compose.
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
```
No service publishes a host port. The API and decoy communicate over an internal-only Docker network. To stop:
```bash
docker compose -f compose.yaml down
```
The SQLite database is kept in the named `honeytrap-data` volume.

### Create and bind a synthetic lab
First create a lab from inside the API container:
```bash
docker compose exec api python -c "from honeytrap import store; from honeytrap.core import build_lab; store.save_lab('compose-lab', build_lab(7, 8))"
```
Then restart the decoy with that lab ID:
```bash
HONEYTRAP_LAB_ID=compose-lab docker compose up -d --force-recreate web-decoy
```
PowerShell:
```powershell
$env:HONEYTRAP_LAB_ID="compose-lab"
docker compose up -d --force-recreate web-decoy
```
The lab manifest includes `asset-000`, which is the decoy's configured asset ID. A temporary peer container attached to `deception-lab` can send requests to `http://web-decoy:8080/`, `/login`, `/documents`, or `/health`. The decoy forwards validated synthetic events to the API.

### API endpoints
- `POST /v1/labs` — create a synthetic lab.
- `POST /v1/labs/{lab_id}/events` — validate and persist decoy telemetry.
- `GET /v1/labs/{lab_id}/events` — replay stored events.
- `GET /v1/labs/{lab_id}/assessment` — calculate behavioural score.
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
The Compose network is marked internal and has no host port mappings. This is a containment baseline, not proof of a hardened sandbox. Docker daemon access remains privileged. The global kill switch is process-local. The telemetry adapter is currently one decoy and one configured lab per Compose deployment. Do not deploy this prototype publicly.

### Research roadmap
1. Add multi-decoy topology orchestration and event replay controls.
2. Build a research console with evidence trails.
3. Measure adaptive policies against static baselines across repeatable trials.
4. Add independent infrastructure containment tests and a formal threat model.

## Research question
Can an autonomous deception policy adapt a synthetic enterprise environment to observed behaviour while remaining safe, explainable, and measurably more effective than a static baseline?
