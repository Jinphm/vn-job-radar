"""Scoring & ranking — single source of truth for industry scores.

Two outputs:
  - industry_scores: 0-100 attractiveness score per industry
    = weighted blend of demand (postings volume), pay (median salary),
      and transparency (salary disclosure rate).
  - skill_demand: per-skill count and share within industry.

Scores are RELATIVE rankings over the given dataset, not absolute measures.
All scores clipped to [SCORE_MIN, SCORE_MAX].

NOTE (RCT-002 fix): an industry with NO disclosed salary has median_salary=NaN.
Its `pay_score` is filled with a NEUTRAL value (50) on purpose so the industry
still gets a finite, rankable score instead of NaN. The lack of salary evidence
is reflected separately by `transparency_score` (which will be 0). Documented in
docs/methodology.md and docs/limitations.md.

The dashboard imports `score_industries` from here (RCT-004) so the scoring
formula lives in exactly one place.
"""
from __future__ import annotations

import argparse

import pandas as pd

from . import config
from .utils import get_logger, read_csv, skills_to_list, write_csv

log = get_logger("scoring")

# Weights (sum = 1.0). Documented in docs/methodology.md. Single source.
W_DEMAND = 0.5
W_PAY = 0.35
W_TRANSPARENCY = 0.15

NEUTRAL_SCORE = 50.0

INDUSTRY_SCORE_COLUMNS = [
    "rank",
    "industry",
    "n_postings",
    "median_salary",
    "disclosure_rate",
    "demand_score",
    "pay_score",
    "transparency_score",
    "score",
]


def minmax(series: pd.Series) -> pd.Series:
    """Scale to 0-100. NaN inputs -> NEUTRAL; no spread -> all NEUTRAL.

    Robust to missing values: any value that cannot be scaled (e.g. an industry
    with no disclosed salary) becomes NEUTRAL rather than NaN.
    """
    s = pd.to_numeric(series, errors="coerce")
    valid = s.dropna()
    if valid.empty or valid.nunique() <= 1:
        return pd.Series(NEUTRAL_SCORE, index=s.index)
    scaled = (s - valid.min()) / (valid.max() - valid.min()) * 100.0
    return scaled.fillna(NEUTRAL_SCORE)


def score_industries(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-industry score table sorted by score desc (deterministic).

    Works on any subset (filter-aware, used by the dashboard). Never returns NaN
    scores. Rank ties are broken by industry name for reproducibility.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=INDUSTRY_SCORE_COLUMNS)

    df = df.copy()
    if "salary_mid" not in df.columns:
        df["salary_mid"] = df[["salary_min", "salary_max"]].apply(
            pd.to_numeric, errors="coerce"
        ).mean(axis=1)

    grouped = (
        df.groupby("industry", dropna=False)
        .agg(
            n_postings=("job_id", "count"),
            median_salary=("salary_mid", "median"),
            disclosure_rate=("salary_is_disclosed", "mean"),
        )
        .reset_index()
    )

    grouped["demand_score"] = minmax(grouped["n_postings"])
    # RCT-002: NaN median (no disclosed salary) -> neutral pay_score, never NaN.
    grouped["pay_score"] = minmax(grouped["median_salary"])
    grouped["transparency_score"] = grouped["disclosure_rate"].fillna(0.0) * 100.0

    grouped["score"] = (
        W_DEMAND * grouped["demand_score"]
        + W_PAY * grouped["pay_score"]
        + W_TRANSPARENCY * grouped["transparency_score"]
    ).clip(config.SCORE_MIN, config.SCORE_MAX)

    # Deterministic order: score desc, then industry name asc for stable ties.
    grouped = grouped.sort_values(
        ["score", "industry"], ascending=[False, True]
    ).reset_index(drop=True)
    grouped.insert(0, "rank", grouped.index + 1)

    grouped["score"] = grouped["score"].round(1)
    grouped["demand_score"] = grouped["demand_score"].round(1)
    grouped["pay_score"] = grouped["pay_score"].round(1)
    grouped["transparency_score"] = grouped["transparency_score"].round(1)
    grouped["median_salary"] = grouped["median_salary"].round(1)
    grouped["disclosure_rate"] = grouped["disclosure_rate"].round(3)
    return grouped[INDUSTRY_SCORE_COLUMNS]


def score_skills(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-industry, per-skill demand counts and share."""
    rows = []
    for _, r in df.iterrows():
        for sk in skills_to_list(r["skills"]):
            rows.append({"industry": r["industry"], "skill": sk})
    if not rows:
        return pd.DataFrame(columns=["industry", "skill", "count", "share_in_industry"])
    long = pd.DataFrame(rows)
    counts = long.groupby(["industry", "skill"]).size().reset_index(name="count")
    totals = long.groupby("industry").size().reset_index(name="industry_total")
    out = counts.merge(totals, on="industry")
    out["share_in_industry"] = (out["count"] / out["industry_total"]).round(3)
    out = out.sort_values(["industry", "count"], ascending=[True, False]).reset_index(drop=True)
    return out[["industry", "skill", "count", "share_in_industry"]]


def main() -> None:
    df = read_csv(config.CLEANED_FILE)
    ind = score_industries(df)
    sk = score_skills(df)
    assert ind["score"].notna().all(), "NaN score produced"
    assert ind["score"].between(config.SCORE_MIN, config.SCORE_MAX).all(), "score out of range"
    write_csv(ind, config.INDUSTRY_SCORE_FILE)
    write_csv(sk, config.SKILL_DEMAND_FILE)
    log.info("Scored %d industries, %d industry-skill rows", len(ind), len(sk))


if __name__ == "__main__":
    argparse.ArgumentParser(description="Score & rank industries and skills.").parse_args()
    main()
