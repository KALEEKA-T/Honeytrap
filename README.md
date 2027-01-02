# HONEYTRAP
## Adaptive Cyber Deception & Autonomous Defence Research Platform

HONEYTRAP is a research platform for building and evaluating **adaptive cyber deception in isolated synthetic enterprise environments**. It creates believable decoy systems, observes interactions, infers behavioural patterns, and tests bounded deception responses under explicit safety constraints.

The research question is:

> Can an autonomous deception system dynamically adapt a synthetic enterprise environment to an intruder's observed behaviour, while remaining safe, explainable, and measurably more effective than static deception?

HONEYTRAP is not a conventional threat-intelligence dashboard or a passive log collector. Its core is the closed loop between a synthetic environment, telemetry, behavioural inference, a deception decision engine, a safety gate, and controlled response.

> **Status:** Architecture and research direction are being redesigned. The repository is not yet a functioning platform. Components are considered complete only after implementation, automated tests, security review, and reproducible verification.

## Research pillars

1. **Synthetic Enterprise Digital Twin** — generate isolated networks of simulated identities, endpoints, services, files, APIs, and decoy assets.
2. **Adaptive Deception Engine** — select and rotate deception strategies based on observed behaviour, starting with explainable policies and later evaluating contextual-bandit or reinforcement-learning methods.
3. **Behaviour and Intent Inference** — reconstruct event sequences and estimate behavioural stages with uncertainty and evidence provenance.
4. **Autonomous Response Orchestrator** — execute only allow-listed, reversible actions inside the lab, behind a mandatory safety-policy gate.
5. **Research & Evaluation Lab** — replay deterministic scenarios and compare adaptive policies against static baselines using defined metrics.

## High-level architecture

`Synthetic Lab → Telemetry Pipeline → Behaviour Inference → Deception Policy → Safety Gate → Response Orchestrator → Synthetic Lab`

All observations, decisions, policy versions, and actions are recorded for replay and evaluation. The control plane and synthetic lab are separated by a narrow, authenticated control interface.

See:
- [Architecture](docs/ARCHITECTURE.md)
- [Research roadmap](docs/ROADMAP.md)
- [Safety and security model](docs/SECURITY.md)

## Proposed stack

- Python 3.12+, FastAPI, Pydantic
- Docker and Docker Compose for isolated lab environments
- PostgreSQL for event, experiment, policy, and audit records
- Redis Streams for an initial event pipeline
- NetworkX for synthetic enterprise topology and relationship modelling
- React + TypeScript for the research console
- pytest, Playwright, GitHub Actions
- OpenTelemetry and Prometheus for observability

These are initial engineering choices, not immutable requirements. Each dependency must earn its place through a working prototype and measurable need.

## Safety boundary

HONEYTRAP is for authorised defensive research in environments owned by the operator. The synthetic enterprise must be isolated from production and personal networks. Decoy credentials must be fabricated and nonfunctional outside the lab. The autonomous controller may only perform allow-listed, reversible actions against lab-managed resources. No retaliation, real-world exploitation, unrestricted outbound access, or autonomous changes to production systems are in scope.

## Research integrity

HONEYTRAP will compare adaptive policies with static baselines. Results must include scenario definitions, policy versions, seeds, metrics, and limitations. Simulated outcomes must never be presented as real-world attack statistics. Novelty claims require a literature review and experimental evidence.

## Development philosophy

Build a vertical slice first: generate one synthetic environment, capture a safe interaction, produce a structured event, make an explainable policy decision, pass it through a safety gate, apply a reversible lab-only response, and replay the experiment. Expand only after that loop is tested.

## License

License selection is pending. Do not assume reuse rights until a license is added.
