from masters_advisor.analyzer import budget_tier, extract_tags


def test_extract_tags_uses_weighted_primary_direction() -> None:
    assert extract_tags("AI Applications and Innovation applied AI product project")[0] == "ai_product"
    assert extract_tags("Data Science statistics data analysis machine learning")[0] == "data_math"
    assert extract_tags("Computer Science distributed systems software engineering cloud")[0] == "ai_cs"
    assert extract_tags("Robotics embedded systems control hardware")[0] == "hardware_robotics"


def test_extract_tags_handles_non_computing_programmes() -> None:
    text = (
        "Medical Ethics and Law MA explores medicine, healthcare, law, ethics, "
        "policy, rights, justice, and regulation in clinical practice."
    )
    tags = extract_tags(text)
    assert tags[0] == "law_policy_ethics"
    assert "health_life" in tags


def test_budget_tier_classifies_rmb_amount() -> None:
    assert budget_tier("200000") == "low"
    assert budget_tier("350000") == "medium"
    assert budget_tier("500000") == "high"
    assert budget_tier("700000") == "very_high"
