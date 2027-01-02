# HONEYTRAP
## Adaptive Cyber Deception & Autonomous Defence Research Platform

HONEYTRAP is a research platform for building and evaluating **adaptive cyber deception in isolated synthetic enterprise environments**. It creates believable decoy systems, observes interactions, infers behavioural patterns, and tests bounded deception responses under explicit safety constraints.

> **Research question:** Can an autonomous deception system adapt a synthetic enterprise environment to observed behaviour while remaining safe, explainable, and measurably more effective than static deception?

HONEYTRAP is not a conventional threat-intelligence dashboard or passive log collector. Its core is the closed loop between a synthetic environment, telemetry, behavioural inference, a deception decision engine, an independent safety gate, and controlled response.

**Prototype v0.2** The rebuild branch now contains a connected synthetic topology, deterministic benign scenario runner, experiment lifecycle controls, and a global kill switch. This remains an early in-memory research prototype, not a production-ready platform. It is an early research prototype, not a production-ready platform.

## What currently works

- Deterministic synthetic enterprise asset generation from a seed.
- Connected asset topology with typed relationship edges.
- Deterministic benign scenario trace generator.
- Experiment status, operator stop, and baseline reset controls.
- Global kill switch that blocks experiment activity until released; stopped experiments require explicit reset.
- Typed, validated interaction-event and action schemas.
- Basic evidence-linked behavioural stage inference.
- Explainable rule-based deception action proposals.
- Independent safety validation of environment, target, and action allow-list.
- Lab-only simulated action execution.
- Reversible action endpoint that restores the previous synthetic asset state.
- FastAPI endpoints and automated unit/API tests.
- GitHub Actions test workflow.

The current prototype stores environments, events, and action history in process memory. Restarting the API loses state. It has no user authentication, persistent database, real networked decoy containers, distributed event bus, or production isolation enforcement. Do not expose it to the public internet or treat it as production-safe.

## Research pillars

1. **Synthetic Enterprise Digital Twin** — generate isolated networks of simulated identities, endpoints, services, files, APIs, and decoy assets.
2. **Adaptive Deception Engine** — select and rotate deception strategies based on observed behaviour, starting with explainable policies and later evaluating contextual-bandit or reinforcement-learning methods.
3. **Behaviour and Intent Inference** — reconstruct event sequences and estimate behavioural stages with uncertainty and evidence provenance.
4. **Autonomous Response Orchestrator** — execute only allow-listed, reversible actions inside the lab, behind a mandatory safety-policy gate.
5. **Research & Evaluation Lab** — replay deterministic scenarios and compare adaptive policies against static baselines using defined metrics.

## Architecture

`Synthetic Lab → Telemetry Pipeline → Behaviour Inference → Deception Policy → Safety Gate → Response Orchestrator → Synthetic Lab`

See [Architecture](docs/ARCHITECTURE.md), [Research roadmap](docs/ROADMAP.md), and [Safety model](docs/SECURITY.md).

## Quick start

Requires Python 3.11 or newer.

```bash
git clone https://github.com/KALEEKA-T/Honeytrap.git
cd Honeytrap
git checkout rebuild/2027-baseline
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

Install and test:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

Start the API:

```bash
uvicorn honeytrap.api:app --reload
```

Open interactive API docs at `http://127.0.0.1:8000/docs`.

## First experiment flow

1. Generate a lab with `POST /environments/generate` using `{"seed":2027,"asset_count":5}`.
2. Inspect the returned assets and topology links.
3. Run the deterministic benign trace with `POST /environments/{environment_id}/scenario/run`.
4. Inspect the current lifecycle using `GET /environments/{environment_id}/status`.
5. Call `POST /environments/{environment_id}/decision` to inspect the evidence-backed assessment and proposed deception action.
6. Call `POST /environments/{environment_id}/execute` to apply the approved simulated action.
7. Call `POST /actions/{action_id}/rollback` to restore the prior synthetic asset state.
8. Stop a run using `POST /environments/{environment_id}/stop`; reset it using `POST /environments/{environment_id}/reset`.

The global emergency stop is `POST /control/kill-switch/activate`. Release it using `POST /control/kill-switch/release`, then explicitly reset each experiment before resuming it.

The API's in-memory storage is intended only for local development. The scenario is synthetic; it does not scan or contact any real host.

## Proposed stack

- Python, FastAPI, Pydantic
- Docker and Docker Compose for future isolated lab environments
- PostgreSQL for persistent event, experiment, policy, and audit records
- Redis Streams for a future event pipeline
- NetworkX for richer topology and relationship modelling
- React + TypeScript for the future research console
- pytest, Playwright, GitHub Actions
- OpenTelemetry and Prometheus for observability

## Safety boundary

HONEYTRAP is for authorised defensive research in environments owned by the operator. The synthetic enterprise must be isolated from production and personal networks. Decoy credentials and data must be fabricated. Autonomous actions must remain allow-listed, reversible, and restricted to lab-managed resources. No retaliation, real-world exploitation, unrestricted outbound access, or autonomous changes to production systems are in scope.

The current API is a local prototype and does not yet enforce infrastructure-level network isolation or operator authentication. Keep it bound to localhost while developing.

## Research integrity

Compare adaptive policies with static baselines. Results must include scenario definitions, policy versions, seeds, metrics, and limitations. Simulated outcomes must never be presented as real-world attack statistics. Novelty claims require a literature review and experimental evidence.

## License

License selection is pending. Do not assume reuse rights until a license is added.
