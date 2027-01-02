# HONEYTRAP — Research Architecture

## 1. Mission and system boundary

HONEYTRAP is an adaptive cyber deception research platform. It creates controlled synthetic enterprise environments and evaluates how deception strategies influence observed interaction and simulated adversary progression.

The architecture has two security domains:

- **Control plane:** experiment management, telemetry processing, behavioural inference, policy selection, safety enforcement, orchestration, audit, and evaluation.
- **Synthetic deception lab:** isolated decoy services, simulated identities, fabricated data, network relationships, and scenario agents.

The control plane does not receive unrestricted shell or network access to the lab. All control actions pass through a narrow authenticated interface and a deterministic safety-policy gate.

## 2. Logical architecture

### 2.1 Experiment manager and scenario registry
Creates experiments from versioned scenario definitions. Each run records scenario version, environment configuration, policy version, random seed, start/end time, and software versions. Supports deterministic reset and replay.

### 2.2 Synthetic Enterprise Generator
Builds a graph of synthetic assets and relationships:
- Hosts, subnets, services, applications, and trust relationships.
- Fabricated users, roles, credentials, and access patterns.
- Decoy documents, shares, APIs, databases, and service banners.
- Ground-truth labels for scenario evaluation.

All generated identities and data are synthetic. A topology manifest describes the environment and is validated before deployment.

### 2.3 Decoy service layer
Runs deliberately instrumented services inside isolated containers. Initial adapters may include a safe SSH interaction simulator, HTTP/API decoys, and synthetic file or database interfaces. Cowrie can be evaluated as one sensor adapter, but it is not the whole product.

Each adapter emits a common event envelope and has explicit resource, network, and action permissions.

### 2.4 Telemetry pipeline
Adapters publish structured events to an event transport. The ingestion service validates schema, authenticates adapter identity, applies size/rate limits, assigns ingestion metadata, and persists events idempotently.

Event envelope minimum:
- event_id, experiment_id, environment_id, sensor_id
- observed_at, ingested_at, schema_version
- event_type, source_asset, target_asset
- interaction attributes and evidence references
- synthetic/real-data classification

Raw observations are immutable. Derived labels and inferences are stored separately with provenance.

### 2.5 Behaviour and intent inference
Consumes ordered events and maintains a session/interaction graph. It identifies observable patterns such as service discovery, authentication probing, credential interaction, resource exploration, and simulated data-access attempts.

Outputs are evidence-backed probability or confidence assessments, not definitive claims about an operator's intent. Each inference includes supporting event IDs, model/rule version, confidence, and timestamp. Initial implementation uses deterministic rules and finite-state models before any learned model is introduced.

### 2.6 Adaptive Deception Decision Engine
Chooses among pre-registered deception actions using current environment state, observed behaviour, policy constraints, and experiment objective.

Research progression:
1. Static baseline policy.
2. Explainable rule-based adaptive policy.
3. Contextual bandit evaluation in deterministic scenarios.
4. Reinforcement-learning research only if a defensible simulator, reward design, and safety case exist.

The engine proposes actions; it does not execute them. Every proposal includes rationale, expected effect, policy version, and confidence/uncertainty.

### 2.7 Safety Policy Gate
Mandatory enforcement point between decision and execution. It validates:
- Target belongs to the current experiment and lab allow-list.
- Action type is explicitly permitted.
- Action is bounded, reversible, and within resource limits.
- No production, host, personal, or external target is reachable.
- Rate and action budgets are not exceeded.
- Experiment is active and not in a stopped/kill state.

Unknown or invalid actions are denied. The gate is deterministic and cannot be bypassed by a learned policy. A global kill switch stops all autonomous actions.

### 2.8 Response Orchestrator
Executes approved lab-only actions such as enabling an additional decoy endpoint, changing a simulated banner, presenting a fabricated resource, increasing telemetry detail, or resetting an environment. It records request, approval/denial, execution result, rollback information, and timestamps.

### 2.9 Research and Evaluation Lab
Replays recorded event traces against versioned policies and compares:
- Static versus adaptive deception.
- Detection and decision latency.
- Interaction depth and duration.
- Decoy engagement and discovery.
- Simulated progression/containment outcomes.
- False-positive and unnecessary-action rates.
- Resource consumption and operational overhead.

Experiments must use repeated runs and report variance, confidence intervals where appropriate, scenario limitations, and reproducibility metadata.

### 2.10 Research console
React/TypeScript interface for environment topology, live experiment state, event timelines, behaviour graph, policy decisions, safety-gate outcomes, replay controls, and evaluation reports. It is an operator/research interface, not merely an alert dashboard.

## 3. Data flow

1. Experiment manager provisions a versioned synthetic environment.
2. Scenario driver or authorised test interaction produces activity.
3. Decoy adapters emit structured telemetry.
4. Ingestion validates and persists events.
5. Behaviour inference updates the session graph and evidence-backed state.
6. Decision engine proposes a deception action.
7. Safety gate approves or denies the proposal.
8. Orchestrator applies an approved reversible action inside the lab.
9. All events and decisions are recorded.
10. Evaluation runner replays the experiment and computes metrics.

## 4. Initial service boundaries

Suggested first implementation:
- `api/`: FastAPI control and research API.
- `environment/`: topology schema, generator, and lab manifests.
- `adapters/`: decoy service adapters and event emitters.
- `telemetry/`: event schema, ingestion, validation, and persistence.
- `inference/`: deterministic behaviour state machine and evidence links.
- `policy/`: static and rule-based policy implementations.
- `safety/`: action allow-list, scope validation, budgets, kill switch.
- `orchestrator/`: approved action execution and rollback.
- `experiments/`: scenario runner, replay, metrics, and reports.
- `web/`: research console.
- `tests/`: unit, integration, safety, and end-to-end tests.

Keep modules in one deployable codebase initially. Split services only when scaling or isolation requirements justify it.

## 5. Core data entities

- Experiment: objective, scenario version, policy version, seed, lifecycle.
- Environment: topology manifest, asset inventory, network boundary.
- Asset: synthetic identity, type, attributes, relationships, lifecycle.
- Event: immutable observation with source and timestamps.
- BehaviourState: evidence-linked inferred state and confidence.
- Policy: versioned decision logic and constraints.
- ActionProposal: proposed action, rationale, target, expected effect.
- SafetyDecision: allow/deny, rule IDs, reason, budget state.
- ActionExecution: result, timestamps, rollback metadata.
- EvaluationRun: metric values, baseline, repetitions, report artifact.

## 6. Reliability and observability

Use health/readiness probes, structured logs, correlation IDs, bounded queues, timeouts, retries with backoff, dead-letter/quarantine handling, and graceful shutdown. Track event throughput, duplicate/rejected events, processing latency, inference latency, policy decision latency, safety denials, action failures, environment health, and experiment completion.

Database migrations must be versioned. Backups and restore procedures must be tested. Experiment data must be exportable with schema and version metadata.

## 7. Security and trust boundaries

- Run lab services in dedicated isolated networks with no route to personal, campus, corporate, or production networks.
- Deny outbound traffic by default.
- Never mount the host Docker socket, credentials, SSH keys, or personal directories into decoys.
- Use non-root containers, least privilege, resource limits, and pinned images.
- Use separate credentials for adapters and operators; support rotation and revocation.
- Authenticate and authorise all control-plane APIs.
- Treat all observed input as hostile; validate schemas and escape rendered content.
- Do not store real credentials or production data in synthetic assets.
- Keep the safety gate independent of the adaptive model.
- Log all autonomous proposals, denials, approvals, executions, and rollbacks.

## 8. First end-to-end research slice

The first milestone should demonstrate one complete safe loop:
1. Generate a small synthetic enterprise with two or three decoy assets.
2. Start the isolated environment from a reproducible manifest.
3. Run a benign scripted interaction scenario.
4. Capture and persist structured events.
5. Infer a simple behaviour state from evidence.
6. Propose a rule-based deception action.
7. Verify the safety gate permits only an in-scope action.
8. Apply a reversible change to a synthetic decoy.
9. Replay the same scenario and compare against a static baseline.

Acceptance requires automated tests for schema validation, event idempotency, deterministic replay, policy decisions, denied out-of-scope actions, kill-switch behaviour, and rollback.

## 9. Explicit non-goals

- Autonomous retaliation or offensive action.
- Interaction with real production identities, credentials, or data.
- Unrestricted network access from decoy services.
- Automatic changes to real enterprise infrastructure.
- Claims that inferred intent is ground truth.
- Claims of research novelty or improved effectiveness without literature review and controlled evaluation.
