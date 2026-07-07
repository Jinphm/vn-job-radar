"""Scoring tests (incl. RCT-002 no-salary-industry regression)."""
import pandas as pd

from src import config
from src.collect_data import generate_sample
from src.scoring import score_industries, score_skills


def test_industry_scores_in_range():
    df = generate_sample(n=300, seed=3)
    scores = score_industries(df)
    assert scores["score"].between(config.SCORE_MIN, config.SCORE_MAX).all()


def test_industry_scores_ranked():
    df = generate_sample(n=300, seed=3)
    scores = score_industries(df)
    assert list(scores["rank"]) == sorted(scores["rank"])
    assert scores["score"].is_monotonic_decreasing


def test_every_industry_scored():
    df = generate_sample(n=300, seed=3)
    scores = score_industries(df)
    assert set(scores["industry"]) == set(df["industry"].unique())


def test_skill_shares_bounded():
    df = generate_sample(n=300, seed=3)
    sk = score_skills(df)
    assert sk["share_in_industry"].between(0, 1).all()
    assert (sk["count"] >= 1).all()


# --- RCT-002 regression: industry with NO disclosed salary ---
def _row(job_id, industry, disclosed):
    return {
        "job_id": job_id,
        "title": "Analyst",
        "title_normalized": "analyst",
        "industry": industry,
        "seniority": "entry",
        "salary_min": 10.0 if disclosed else None,
        "salary_max": 15.0 if disclosed else None,
        "salary_currency": "VND",
        "salary_is_disclosed": disclosed,
        "city": "Hà Nội",
        "work_mode": "onsite",
        "skills": '["excel"]',
        "exp_years_min": 0,
        "posted_date": "2026-01-01",
        "source": "unit_test",
        "scraped_at": "2026-07-07T00:00:00Z",
        "is_sample_data": True,
        "confidence_level": "low",
        "notes": "",
    }


def test_industry_with_no_disclosed_salary_has_finite_score():
    rows = (
        [_row(f"A{i}", "HasSalary", True) for i in range(5)]
        + [_row(f"B{i}", "NoSalary", False) for i in range(5)]
    )
    df = pd.DataFrame(rows)
    scores = score_industries(df)
    assert scores["score"].notna().all(), "NaN score produced for no-salary industry"
    assert scores["score"].between(config.SCORE_MIN, config.SCORE_MAX).all()
    assert set(scores["industry"]) == {"HasSalary", "NoSalary"}
    # No-salary industry gets transparency 0 but stays rankable.
    no_sal = scores[scores["industry"] == "NoSalary"].iloc[0]
    assert no_sal["transparency_score"] == 0.0


def test_all_undisclosed_dataset_no_nan():
    rows = [_row(f"X{i}", "OnlyOne", False) for i in range(6)]
    scores = score_industries(pd.DataFrame(rows))
    assert scores["score"].notna().all()


def test_empty_df_returns_empty_scores():
    scores = score_industries(pd.DataFrame(columns=config.REQUIRED_COLUMNS))
    assert scores.empty
    assert "score" in scores.columns


def test_deterministic_ranking():
    df = generate_sample(n=250, seed=9)
    a = score_industries(df)
    b = score_industries(df)
    pd.testing.assert_frame_equal(a, b)


def test_dashboard_uses_same_scoring_source():
    # RCT-004: dashboard must delegate to src.scoring, not re-implement.
    import re
    from pathlib import Path

    app = Path(__file__).resolve().parent.parent / "dashboard" / "app.py"
    text = app.read_text(encoding="utf-8")
    assert "from src.scoring import score_industries" in text
    # No second hard-coded 0.5/0.35/0.15 blend left in the dashboard.
    assert not re.search(r"0\.5\s*\*.*demand_score", text)
