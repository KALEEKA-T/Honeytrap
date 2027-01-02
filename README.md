# HONEYTRAP
## Adaptive Cyber Deception Research Platform

HONEYTRAP is a local-first research system for testing whether adaptive deception policies can outperform static decoys in controlled, synthetic enterprise environments.

### Implemented
- Deterministic synthetic enterprise topology generation.
- SQLite persistence for lab manifests and synthetic events.
- Three profile-specific synthetic HTTP decoys: web, identity and files.
- Decoy-to-API telemetry forwarding with schema, source and asset validation.
- Evidence-backed behavioural scoring and explainable policy proposals.
- Repeatable synthetic policy evaluation comparing a fixed static profile with an adaptive profile selector.
- Per-trial results and aggregate profile-match metrics.
- Internal-only Docker network, no published host ports, non-root containers, read-only filesystems, dropped capabilities and resource limits.
- Event retrieval, per-lab stop and process-local kill switch.
- Automated tests and GitHub Actions CI.

This is an early research prototype, not a production honeypot. It does not accept credentials, execute commands, proxy traffic, or contact external systems. Keep all services inside the isolated Docker network.

### Run the lab
Requires Docker Engine and Docker Compose.
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
```
Create a sample lab:
```bash
docker compose exec api python -c "from honeytrap import store; from honeytrap.core import build_lab; store.save_lab('compose-lab', build_lab(7, 8))"
```
Bind decoys to it:
```bash
HONEYTRAP_LAB_ID=compose-lab docker compose up -d --force-recreate
```
PowerShell:
```powershell
$env:HONEYTRAP_LAB_ID="compose-lab"
docker compose up -d --force-recreate
```
The seed-7 manifest maps `asset-000` to web, `asset-002` to identity and `asset-003` to files. A peer container on the internal network can access:
- `http://web-decoy:8080/` and `/status`
- `http://identity-decoy:8080/login` and `/mfa`
- `http://files-decoy:8080/documents` and `/share`
- Each decoy also exposes `/health`.

### Research experiment
Run a deterministic 90-trial comparison:
```http
POST /v1/labs/{lab_id}/experiments/compare
Content-Type: application/json

{"seed": 17, "trials": 90}
```
The response includes static and adaptive profile-match rates, their difference, and per-trial expected/selected profiles. The static baseline always selects the web decoy; the adaptive selector uses synthetic event labels to select web, identity or files.

**Interpretation boundary:** this benchmark is intentionally simple and synthetic. It validates the experiment harness and policy-routing logic; it is not evidence that HONEYTRAP improves real-world detection, containment or attacker engagement. The policy and trace generator share a deliberately small label vocabulary, so results should not be treated as independent scientific validation.

### API endpoints
- `POST /v1/labs` — create a synthetic lab.
- `POST /v1/labs/{lab_id}/events` — validate and persist decoy telemetry.
- `GET /v1/labs/{lab_id}/events` — retrieve stored events for replay.
- `GET /v1/labs/{lab_id}/assessment` — calculate behavioural score.
- `POST /v1/labs/{lab_id}/decision` — return an advisory policy proposal and safety verdict.
- `POST /v1/labs/{lab_id}/experiments/compare` — compare static and adaptive routing over deterministic trials.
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

### Next research milestones
1. Add richer scenario families and independent policy evaluation.
2. Measure decoy interaction depth, event coverage and policy cost.
3. Build a research console with an event timeline and experiment comparison.
4. Add independent infrastructure containment tests and a formal threat model.

## Research question
Can an autonomous deception policy adapt a synthetic enterprise environment to observed behaviour while remaining safe, explainable, and measurably more effective than a static baseline?
