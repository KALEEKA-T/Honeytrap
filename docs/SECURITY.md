# Security Model and Safe Deployment

HONEYTRAP is a defensive research and monitoring platform. Honeypots intentionally receive hostile traffic; their containment is a primary security requirement.

## Mandatory deployment controls
- Deploy sensors only in a dedicated isolated VM/VPC or lab network.
- Do not bridge the sensor to a home, campus, or corporate LAN.
- Deny outbound traffic by default and document every exception.
- Do not mount host root, Docker socket, SSH keys, cloud credentials, or personal directories into a sensor.
- Run as non-root, drop unnecessary capabilities, set CPU/memory/PID limits, and use a read-only filesystem where supported.
- Keep database, message transport, and administrative interfaces private.
- Use unique per-sensor credentials; support rotation and revocation.
- Keep secrets out of Git, images, logs, screenshots, and issue reports.
- Apply TLS to traffic crossing untrusted networks.
- Treat captured payloads, usernames, commands, and filenames as attacker-controlled data.
- Escape output, parameterise queries, and restrict file access in analyst tooling.
- Define retention, access, and deletion policies before collecting data.

## Data handling
Store only fields required for security analysis. Separate raw observations from derived enrichment. Record source and retrieval timestamps for derived intelligence. Avoid collecting unrelated personal data. Restrict raw event access and document retention periods.

## Incident response
If a sensor appears compromised or begins unexpected outbound activity: isolate it at the network layer, preserve relevant logs, revoke its credentials, rebuild from a known-good image, and review the control-plane boundary before reconnecting.

## Responsible use
Operate sensors only on infrastructure you own or are explicitly authorised to monitor. Do not use captured data to identify, contact, exploit, or retaliate against visitors.
