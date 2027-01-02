# Synthetic policy evaluation

The experiment runner compares two deterministic routing policies across repeatable synthetic traces.

## Baselines
- **Static:** always selects the web decoy.
- **Adaptive:** selects web, identity or files based on synthetic event labels in the trace.

## Run
Call `POST /v1/labs/{lab_id}/experiments/compare` with:
```json
{"seed":17,"trials":90}
```
The API returns:
- Static profile-match rate.
- Adaptive profile-match rate.
- Difference between those rates.
- Per-trial expected profile and each policy's selected profile.

The seed and trial count make the trace set reproducible. Trial count is bounded between 10 and 5,000.

## Important validity limitation
This is a harness smoke benchmark, not an empirical security evaluation. The trace generator and adaptive selector use the same small synthetic event vocabulary. That makes the expected adaptive advantage largely built into the toy task. It does not establish superiority against real attackers or realistic independent scenarios. A stronger study must define held-out scenario families, independent ground-truth labels, policy costs, false-positive/false-action measures, and repeated seeds before making efficacy claims.
