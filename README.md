# HONEYTRAP
## Adaptive Cyber Deception Research Platform

HONEYTRAP is a local-first research system for testing whether adaptive deception policies can outperform static decoys in controlled, synthetic enterprise environments.

### What this clean rebuild implements
- Deterministic synthetic enterprise topology generation.
- Event ingestion with SQLite persistence.
- Evidence-backed behavioural scoring.
- Explainable deception recommendations.
- A fail-closed safety gate: only reversible, allow-listed actions against assets in the generated lab are eligible.
- Experiment replay and a kill switch.
- API and automated tests.

This is a research prototype, not a production honeypot. It does not expose real services, attack systems, or execute commands. Keep the API bound to localhost.

### Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
uvicorn honeytrap.api:app --reload --host 127.0.0.1
```
Open http://127.0.0.1:8000/docs.

### First experiment
1. POST `/v1/labs` with `{"seed": 7, "asset_count": 8}`.
2. POST `/v1/labs/{lab_id}/scenario`.
3. GET `/v1/labs/{lab_id}/assessment`.
4. POST `/v1/labs/{lab_id}/decision` to receive a proposed action and safety verdict.
5. POST `/v1/control/kill-switch` to halt further action approvals.

### Safety boundary
All assets and events are synthetic. The decision endpoint returns recommendations only; no network or host actions are executed. SQLite stores local research state in `data/honeytrap.db` by default. Do not deploy this prototype publicly.

### Research roadmap
1. Validate static versus adaptive policies with repeatable trials and confidence intervals.
2. Add a container-backed decoy lab with deny-by-default egress and resource limits.
3. Add a replay console and analyst-facing evidence trails.
4. Add independent containment tests and a formal threat model.

## Research question
Can an autonomous deception policy adapt a synthetic enterprise environment to observed behaviour while remaining safe, explainable, and measurably more effective than a static baseline?
