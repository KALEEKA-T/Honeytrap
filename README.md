# HONEYTRAP
## Adaptive Cyber Deception Research Platform

HONEYTRAP is a local-first research system for testing whether adaptive deception policies can outperform static decoys in controlled, synthetic enterprise environments.

### Implemented
- Deterministic synthetic enterprise topology generation.
- SQLite persistence for lab manifests and synthetic events.
- Repeatable synthetic scenario traces and evidence-backed behavioural scoring.
- Explainable deception policy proposals and fail-closed scope checks.
- Three profiled synthetic HTTP decoys: web, identity and file services.
- Decoy-to-API telemetry forwarding with schema, source and asset validation.
- Internal-only Docker network, no published host ports, non-root containers, read-only filesystems, dropped capabilities and resource limits.
- Event retrieval/replay endpoint, per-lab stop and process-local kill switch.
- Automated tests and GitHub Actions CI.

This is an early research prototype, not a production honeypot. It does not accept credentials, execute commands, proxy traffic, or contact external systems. Keep all services inside the isolated Docker network.

### Run the lab
Requires Docker Engine and Docker Compose.
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
```
Create a sample lab containing the three decoy assets:
```bash
docker compose exec api python -c "from honeytrap import store; from honeytrap.core import build_lab; store.save_lab('compose-lab', build_lab(7, 8))"
```
Bind all three decoys to that lab by setting the environment variable and recreating the stack:
```bash
HONEYTRAP_LAB_ID=compose-lab docker compose up -d --force-recreate
```
PowerShell:
```powershell
$env:HONEYTRAP_LAB_ID="compose-lab"
docker compose up -d --force-recreate
```
The deterministic manifest includes `asset-000` (web), `asset-002` (identity) and `asset-003` (file). A peer container on the internal network can access:
- `http://web-decoy:8080/` and `/status`
- `http://identity-decoy:8080/login` and `/mfa`
- `http://files-decoy:8080/documents` and `/share`
- Each decoy also exposes `/health`.

### API endpoints
- `POST /v1/labs` — create a synthetic lab.
- `POST /v1/labs/{lab_id}/events` — validate and persist decoy telemetry.
- `GET /v1/labs/{lab_id}/events` — retrieve stored events for replay.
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
The Compose network is internal and has no host port mappings. This is a containment baseline, not proof of a hardened sandbox. Docker daemon access remains privileged. The global kill switch is process-local. The three decoys use a deterministic sample asset mapping and one configured lab ID per Compose deployment. Do not deploy publicly.

### Research roadmap
1. Add decoy health and telemetry completeness monitoring.
2. Build a research console with event timeline and evidence trails.
3. Measure adaptive policies against static baselines across repeatable trials.
4. Add independent infrastructure containment tests and a formal threat model.

## Research question
Can an autonomous deception policy adapt a synthetic enterprise environment to observed behaviour while remaining safe, explainable, and measurably more effective than a static baseline?
