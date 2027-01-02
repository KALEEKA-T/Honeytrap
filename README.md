# HONEYTRAP
## Adaptive Cyber Deception Research Platform

HONEYTRAP is a local-first research system for testing adaptive deception policies in controlled synthetic enterprise environments.

## Research console
Run the API locally:
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
uvicorn honeytrap.api:app --reload --host 127.0.0.1
```
Open **http://127.0.0.1:8000/console/**. The console creates or loads labs, runs a synthetic scenario, displays assets and event history, shows behavioural evidence and policy recommendations, and plots the static-versus-adaptive synthetic benchmark.

## Implemented
- Deterministic synthetic topology and SQLite event persistence.
- Three profile-specific synthetic HTTP decoys: web, identity and files.
- Validated decoy telemetry ingestion and event retrieval.
- Evidence-backed behavioural scoring and explainable policy proposals.
- Per-asset adaptive decoy selection using recency-weighted evidence, confidence thresholds, deterministic tie-breaking and safe defaults.
- Adaptive policy endpoint with explicit synthetic-only profile allow-list; decisions remain advisory and never execute actions.
- Repeatable synthetic policy comparison with per-trial results.
- Browser research console for lab operations, event timeline, assessment, policy verdict and experiment charts.
- Internal-only Docker network, no published host ports, non-root containers, read-only filesystems, dropped capabilities and resource limits.
- Per-lab stop, process-local kill switch and automated tests.

This is an early research prototype, not a production honeypot. It does not accept credentials, execute commands, proxy traffic or contact external systems. Keep all services isolated and do not deploy publicly.

## Container lab
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
```
The API and console have no host port mapping. For browser access use the local development command above. Container networking remains internal-only.

## Adaptive policy model
The selector scores a small, documented event vocabulary independently for each synthetic asset. Recent observations receive greater weight; unknown event kinds are ignored. A profile is selected only after the minimum observation count and confidence threshold are met; otherwise the engine returns the safe `web` baseline. The selector is deterministic and explainable. It is a research hypothesis encoded as weights, not a trained model or a claim about real attacker intent.

## Experiment validity
The current benchmark is a deterministic synthetic harness. The adaptive selector and trace generator share a small event vocabulary, so the result is not evidence of real-world defensive efficacy. Held-out scenario families and independent ground-truth labels are required for scientific claims.

## API
- `POST /v1/labs`
- `POST /v1/labs/{lab_id}/scenario`
- `GET /v1/labs/{lab_id}/events`
- `GET /v1/labs/{lab_id}/assessment`
- `GET /v1/labs/{lab_id}/adaptive-policy/{asset_id}`
- `POST /v1/labs/{lab_id}/decision`
- `POST /v1/labs/{lab_id}/experiments/compare`
- `POST /v1/labs/{lab_id}/stop`
