"""Deterministic synthetic enterprise topology generator."""

from hashlib import sha256

from honeytrap.schemas import Asset, EnvironmentManifest, TopologyLink


def generate_environment(seed: int, asset_count: int = 5) -> EnvironmentManifest:
    """Generate a reproducible, connected, lab-only synthetic enterprise."""
    if asset_count < 2 or asset_count > 50:
        raise ValueError("asset_count must be between 2 and 50")

    digest = sha256(str(seed).encode("utf-8")).hexdigest()[:10]
    environment_id = f"lab-{digest}"
    templates = [
        ("edge-gateway", "host"),
        ("identity-service", "service"),
        ("finance-api", "api"),
        ("engineering-share", "document"),
        ("svc-backup", "identity"),
    ]
    assets: list[Asset] = []
    for index in range(asset_count):
        name, asset_type = templates[index % len(templates)]
        asset_id = f"asset-{index + 1:03d}"
        assets.append(
            Asset(
                asset_id=asset_id,
                name=f"{name}-{digest[:4]}",
                asset_type=asset_type,
                zone="lab",
                attributes={"synthetic": True, "seed": seed},
            )
        )

    relationship_by_pair = {
        ("host", "service"): "hosts",
        ("service", "api"): "authenticates_to",
        ("api", "document"): "accesses",
        ("document", "identity"): "stores",
    }
    links: list[TopologyLink] = []
    for index in range(asset_count - 1):
        source, target = assets[index], assets[index + 1]
        relationship = relationship_by_pair.get(
            (source.asset_type, target.asset_type), "exposes"
        )
        links.append(
            TopologyLink(
                source_asset_id=source.asset_id,
                target_asset_id=target.asset_id,
                relationship=relationship,
            )
        )

    return EnvironmentManifest(
        environment_id=environment_id, seed=seed, assets=assets, links=links
    )
