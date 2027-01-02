# HONEYTRAP Safety and Security Model

## 1. Purpose

HONEYTRAP deliberately exposes decoy services to hostile or simulated interactions. Its highest-priority security objective is to ensure that these interactions remain contained within an isolated research environment and that autonomous responses cannot affect systems outside that environment.

## 2. Mandatory isolation controls

- Run synthetic environments in a dedicated VM or cloud network with explicit isolation.
- Do not bridge the lab to home, campus, corporate, or production networks.
- Deny outbound network traffic by default.
- Do not mount host root, Docker socket, SSH keys, cloud credentials, personal directories, or production data into decoys.
- Run containers as non-root, drop unnecessary capabilities, set CPU/memory/PID limits, and use read-only filesystems where feasible.
- Keep databases, event transport, and administrative interfaces private.
- Pin container images and dependencies; scan and update them through a controlled process.
- Use fabricated identities, credentials, documents, and data only.
- Do not allow decoy sessions to access the host or unrestricted external services.

## 3. Autonomous action safety

The adaptive decision engine is untrusted from an execution perspective. It may propose actions but cannot directly execute them.

Every action must pass an independent deterministic safety gate. The gate must verify:
- The target is registered to the active experiment.
- The target is inside the current lab boundary.
- The action type is explicitly allow-listed.
- The action is bounded and reversible.
- Resource and frequency budgets are not exceeded.
- The experiment has not been stopped.
- No production or external target is referenced.

Unknown, malformed, ambiguous, or out-of-scope actions are denied. The safety gate must not be trained, overridden, or bypassed by a learned policy. A global kill switch must stop autonomous execution immediately.

Initial autonomous actions are restricted to synthetic lab state, such as enabling a prebuilt decoy, changing a simulated banner, presenting a fabricated resource, increasing instrumentation, or resetting a lab environment. No real-world blocking, exploitation, credential use, or retaliation is permitted.

## 4. Control-plane security

- Authenticate adapters independently from human operators.
- Use least-privilege identities, scoped credentials, rotation, and revocation.
- Enforce authorisation on every API operation.
- Apply TLS across untrusted network boundaries.
- Validate payload size, schema, type, and rate.
- Use parameterised database queries and safe output encoding.
- Keep secrets out of source control, container layers, logs, and screenshots.
- Audit experiment lifecycle changes, policy changes, action proposals, safety decisions, executions, and rollbacks.
- Separate research/admin privileges from read-only analyst privileges.

## 5. Data integrity and privacy

- Use synthetic data by default.
- Preserve raw observations and store derived inferences separately.
- Record event source, timestamps, schema version, and provenance.
- Avoid collecting unrelated personal data.
- Define retention and deletion rules before any real sensor data is collected.
- Escape attacker-controlled values in UI and report outputs.
- Clearly label simulated events and synthetic experiment results.

## 6. Threats to consider

- Malicious or malformed input to decoy services.
- Escape attempts from a container or VM.
- Compromise of a decoy adapter or sensor credential.
- Event injection, replay, duplication, or poisoning.
- Compromised policy/model output attempting an out-of-scope action.
- Misconfiguration that exposes lab networks or control interfaces.
- Resource exhaustion and unbounded event growth.
- False inference and misleading evaluation metrics.

## 7. Incident response

If a lab component behaves unexpectedly or appears compromised:
1. Stop autonomous actions using the kill switch.
2. Isolate the affected lab network at the infrastructure layer.
3. Preserve relevant audit and telemetry records.
4. Revoke affected adapter credentials.
5. Rebuild the environment from a known-good, versioned manifest.
6. Review the control-plane boundary and deployment configuration before restarting.

## 8. Responsible use

Operate HONEYTRAP only on infrastructure owned by the operator or explicitly authorised for research. Do not use observed information to identify, contact, exploit, or retaliate against visitors. Do not expose real credentials or production data as decoys.
