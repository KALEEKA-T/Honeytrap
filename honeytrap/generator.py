"""Deterministic synthetic enterprise topology generator."""

from hashlib import sha256

from honeytrap.schemas import Asset, EnvironmentManifest


def generate_environment(seed: int, asset_count: int = 5) -> EnvironmentManifest:
    """Generate a reproducible lab-only topology with fabricated assets."""
    if asset_count < 2 or asset_count > 50:
        raise ValueError("asset_count must be between 2 and 50")

    digest = sha256(str(seed).encode("utf-8")).hexdigest()[:10]
    environment_id = f"lab-{digest}"
    templates = [
        ("gateway", "host"),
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
                attributes={
                    "synthetic": True,
                    "seed": seed,
                    "relationships": [f"asset-{(index % asset_count) + 1:03d}"],
                },
            )
        )
    return EnvironmentManifest(environment_id=environment_id, seed=seed, assets=assets)
