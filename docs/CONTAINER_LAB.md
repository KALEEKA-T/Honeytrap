# Container-backed synthetic decoy

This milestone adds one read-only synthetic HTTP decoy. It returns fabricated portal, identity-gateway, and document-index content. It does not accept credentials, execute commands, proxy traffic, or contact external systems.

## Start
From the repository root:
```bash
docker compose -f compose.yaml build
docker compose -f compose.yaml up -d
docker compose -f compose.yaml logs -f web-decoy
```

The service has no published host port. The Docker network is marked `internal: true`, so it is isolated from external networks. It is reachable only from containers attached to `deception-lab`. To stop it:
```bash
docker compose -f compose.yaml down
```

## Inspect synthetic behaviour
Requests from a temporary peer container on the same network can use:
- `http://web-decoy:8080/`
- `http://web-decoy:8080/login`
- `http://web-decoy:8080/documents`
- `http://web-decoy:8080/health`

Each request emits one JSON event to the container log. The event is currently a stdout telemetry record; it is not yet forwarded into the SQLite experiment store. The next integration milestone will add a bounded local event collector and explicit schema validation.

## Security controls
- No host port mapping.
- Internal-only Docker network.
- Read-only container filesystem and temporary `/tmp`.
- All Linux capabilities dropped.
- No-new-privileges, non-root user, PID/memory/CPU limits.
- Only fixed GET routes return content; other methods are rejected.

This is a development containment baseline, not proof of a hardened production sandbox. Docker daemon access remains privileged, and host-level controls and adversarial containment tests are still required.
