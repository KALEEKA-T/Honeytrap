# HONEYTRAP Research and Engineering Roadmap

This roadmap prioritises a working, safe research loop over a large collection of disconnected features. Dates should be assigned only after the initial implementation effort is measured.

## Phase 0 — Research framing and safety architecture
- [x] Preserve the original main branch and create an isolated rebuild branch.
- [x] Select adaptive cyber deception and autonomous systems as the project direction.
- [ ] Conduct a focused literature review: honeypots, adaptive deception, moving-target defence, cyber ranges/digital twins, autonomous response, and evaluation methods.
- [ ] Define research questions, hypotheses, baselines, and measurable outcomes.
- [ ] Define threat model, lab isolation model, action allow-list, and kill-switch semantics.
- [ ] Freeze initial event envelope, topology schema, and experiment manifest.

**Exit gate:** architecture review, documented research gap, and testable hypotheses.

## Phase 1 — Synthetic Enterprise Digital Twin
- [x] Define typed schemas for synthetic assets and topology relationships.
- [x] Build deterministic topology generator with configurable seed.
- [ ] Generate fabricated users, roles, services, documents, and decoy resources.
- [ ] Validate manifests and reject unsafe network/mount configurations.
- [ ] Deploy a small environment with Docker Compose and resource limits.
- [x] Add process-local experiment status, stop, and baseline reset operations.
- [ ] Add Docker environment health, reset, and teardown operations.

**Progress:** deterministic connected topology and process-local reset are implemented. Docker isolation and teardown are not implemented.

**Exit gate:** the same seed and configuration produce a reproducible, isolated environment.

## Phase 2 — Telemetry and interaction instrumentation
- [ ] Define versioned event envelope and schema validation.
- [ ] Build one decoy adapter and a benign scenario driver.
- [ ] Implement authenticated ingestion and PostgreSQL persistence.
- [ ] Add idempotency, event ordering metadata, bounded retries, and quarantine.
- [ ] Add event correlation and an immutable raw-observation store.
- [ ] Test malformed input, duplicate delivery, service outage, and restart recovery.

**Exit gate:** a scripted interaction is captured, stored once, and traceable to its source asset and experiment.

## Phase 3 — Behaviour reconstruction
- [ ] Build session and interaction graph.
- [ ] Implement deterministic behaviour state machine.
- [ ] Attach supporting event IDs to every inferred stage.
- [ ] Represent uncertainty and distinguish observation from inference.
- [ ] Add timeline and graph views to the research console.
- [ ] Build labelled synthetic scenarios for evaluation.

**Exit gate:** behaviour stages can be reconstructed from event evidence and replayed deterministically.

## Phase 4 — Adaptive deception engine
- [ ] Define action vocabulary and policy interface.
- [ ] Implement a static baseline policy.
- [ ] Implement explainable rule-based adaptive policy.
- [ ] Record proposals, rationale, policy version, and expected outcomes.
- [ ] Add policy simulation mode before enabling execution.
- [ ] Compare adaptive and static policies in repeated controlled runs.

**Exit gate:** policy choices are explainable, reproducible, and demonstrably different from the baseline in defined scenarios.

## Phase 5 — Safety-gated autonomous orchestration
- [ ] Implement independent target-scope validation.
- [ ] Implement action allow-list and resource/action budgets.
- [ ] Implement deterministic deny-by-default safety gate.
- [x] Implement process-local global kill switch and experiment stop state.
- [x] Implement reversible in-memory lab-only actions and rollback.
- [ ] Test attempted out-of-scope actions, policy bypass attempts, and rollback failures.
- [ ] Audit every proposal, safety decision, execution, and rollback.

**Progress:** deterministic in-memory action allow-list, rollback, experiment stop, and global kill switch are implemented. Infrastructure-level isolation and operator authentication remain open.

**Exit gate:** only explicitly allowed reversible actions can execute against the current isolated lab.

## Phase 6 — Research evaluation and replay
- [ ] Implement deterministic trace replay.
- [ ] Define metrics: interaction depth, dwell time, decoy engagement, detection latency, decision latency, false-positive rate, unnecessary action rate, and resource overhead.
- [ ] Define static baseline and controlled scenario families.
- [ ] Run repeated trials and report variance and confidence intervals where appropriate.
- [ ] Add exportable experiment reports with full provenance.
- [ ] Document limitations and threats to validity.

**Exit gate:** another researcher can reproduce the experiment and compare policies using the same scenario definitions.

## Phase 7 — Advanced adaptive research
- [ ] Evaluate contextual bandits in a bounded simulation.
- [ ] Compare against rule-based and static policies.
- [ ] Define reward functions and analyse reward hacking and unintended incentives.
- [ ] Consider reinforcement learning only after simulator validity and safety controls are established.
- [ ] Evaluate generalisation across unseen scenario configurations.
- [ ] Publish reproducible benchmarks and a research paper/preprint only when results justify it.

**Exit gate:** evidence supports whether advanced learning improves outcomes, not merely whether it can be integrated.

## Phase 8 — Productisation
- [ ] Multi-tenant architecture and strict tenant isolation.
- [ ] Enterprise identity integration and RBAC.
- [ ] Deployment profiles for customer-controlled environments.
- [ ] Policy governance, approvals, audit export, and retention controls.
- [ ] Performance, resilience, security, and penetration testing.
- [ ] Operational support, upgrade, rollback, and incident runbooks.
- [ ] Customer discovery and validation of the actual problem and buying criteria.

**Exit gate:** validated customer need, production security review, operational readiness, and a supportable deployment model.

## Research success criteria

HONEYTRAP should not claim success because it has a dashboard or uses machine learning. It should demonstrate:
- Reproducible environments and scenarios.
- A measurable difference between static and adaptive deception.
- Evidence-backed behaviour inference.
- Safe, bounded, reversible autonomous actions.
- Transparent evaluation, including negative results.
- A credible path to deployment without weakening isolation.

## Definition of done

A feature is complete only when implemented, tested, documented, threat-modelled, and reproducibly verified. A planned capability is not a completed feature. Synthetic experiment results must be labelled as synthetic.
