"""Repeatable synthetic evaluation of static and adaptive deception policies."""
from __future__ import annotations
from collections import Counter
from hashlib import sha256
from statistics import mean
from typing import Any

PROFILES=("web","identity","files")

def _trace(seed: int, trial: int) -> list[str]:
    """Deterministic synthetic interaction trace with one expected service profile."""
    digest=sha256(f"honeytrap-eval:{seed}:{trial}".encode()).digest()
    expected=PROFILES[digest[0] % len(PROFILES)]
    # Include a short discovery prefix and a profile-specific signal.
    signal={"web":"service_discovery","identity":"identity_probe","files":"document_access"}[expected]
    return ["service_discovery", signal, signal]

def _adaptive(events: list[str]) -> str:
    counts=Counter(events)
    if counts["identity_probe"] > 0: return "identity"
    if counts["document_access"] > 0: return "files"
    return "web"

def _static(events: list[str]) -> str:
    # Static baseline always exposes the same web profile.
    return "web"

def compare_policies(seed: int=17, trials: int=90) -> dict[str, Any]:
    if not 10 <= trials <= 5000:
        raise ValueError("trials must be between 10 and 5000")
    rows=[]
    for index in range(trials):
        events=_trace(seed,index)
        expected=next((p for p,s in (("web","service_discovery"),("identity","identity_probe"),("files","document_access")) if s in events[1:]),"web")
        static_hit=_static(events)==expected
        adaptive_hit=_adaptive(events)==expected
        rows.append({"trial":index,"expected_profile":expected,"static_profile":_static(events),
                     "adaptive_profile":_adaptive(events),"static_match":static_hit,"adaptive_match":adaptive_hit})
    static_rate=mean(r["static_match"] for r in rows)
    adaptive_rate=mean(r["adaptive_match"] for r in rows)
    return {
      "mode":"synthetic-deterministic-policy-evaluation",
      "seed":seed,"trials":trials,
      "metrics":{"static_match_rate":round(static_rate,4),"adaptive_match_rate":round(adaptive_rate,4),
                 "adaptive_minus_static":round(adaptive_rate-static_rate,4)},
      "interpretation":"Synthetic policy-routing benchmark only; not evidence of real-world attacker behaviour or security effectiveness.",
      "trial_results":rows,
    }
