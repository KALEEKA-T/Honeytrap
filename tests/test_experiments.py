from honeytrap.experiments import compare_policies

def test_policy_comparison_is_deterministic():
    assert compare_policies(seed=11,trials=30)==compare_policies(seed=11,trials=30)

def test_adaptive_policy_matches_synthetic_profiles_better_than_static():
    result=compare_policies(seed=17,trials=90)
    assert result["metrics"]["adaptive_match_rate"] > result["metrics"]["static_match_rate"]
    assert result["metrics"]["adaptive_minus_static"] > 0
    assert result["mode"]=="synthetic-deterministic-policy-evaluation"

def test_trial_bounds_are_enforced():
    try:
        compare_policies(trials=9)
    except ValueError as exc:
        assert "between 10 and 5000" in str(exc)
    else:
        raise AssertionError("Expected invalid trial count to be rejected")
