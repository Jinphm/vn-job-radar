"""Analysis orchestrator: run full pipeline and emit final dataset + summary.

CLI:
    python -m src.analyze          # collect(sample) -> clean -> validate -> score -> final
    python -m src.analyze --skip-collect   # reuse existing raw
"""
from __future__ import annotations

import argparse

import pandas as pd

from . import clean_data, collect_data, config, scoring, validate_data
from .utils import get_logger, read_csv, skills_to_list, write_csv

log = get_logger("analyze")


def summarize(df: pd.DataFrame) -> dict:
    """Return headline metrics used by report & dashboard."""
    disclosed = df[df["salary_is_disclosed"]].copy()
    disclosed["salary_mid"] = disclosed[["salary_min", "salary_max"]].mean(axis=1)
    all_skills = [s for v in df["skills"] for s in skills_to_list(v)]
    top_skills = pd.Series(all_skills).value_counts().head(10)
    return {
        "n_postings": int(len(df)),
        "n_industries": int(df["industry"].nunique()),
        "n_cities": int(df["city"].nunique()),
        "pct_salary_disclosed": round(float(df["salary_is_disclosed"].mean()) * 100, 1),
        "median_salary_disclosed": round(float(disclosed["salary_mid"].median()), 1) if len(disclosed) else None,
        "top_skills": top_skills.to_dict(),
        "is_sample_data": bool(df["is_sample_data"].astype(bool).all()),
    }


def run_pipeline(skip_collect: bool = False, n: int = 600) -> pd.DataFrame:
    """Run collect -> clean -> validate -> score -> final. Returns final df."""
    if not skip_collect:
        collect_data.main(n)
    raw = read_csv(config.RAW_FILE)

    cleaned = clean_data.clean(raw)
    write_csv(cleaned, config.CLEANED_FILE)

    issues = validate_data.validate(cleaned)
    if issues:
        for i in issues:
            log.error("VALIDATION: %s", i)
        raise validate_data.ValidationError(f"{len(issues)} validation issue(s); aborting.")

    scoring.main()  # writes industry_scores.csv + skill_demand.csv

    final = write_csv(cleaned, config.FINAL_FILE)
    log.info("Final dataset -> %s", final)

    m = summarize(cleaned)
    log.info("Summary: %s", {k: v for k, v in m.items() if k != "top_skills"})
    if m["is_sample_data"]:
        log.warning("Dataset is SAMPLE data (is_sample_data=True) — do not present as real.")
    return cleaned


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Run the VN Job Radar pipeline end-to-end.")
    p.add_argument("--skip-collect", action="store_true", help="reuse existing raw file")
    p.add_argument("-n", "--rows", type=int, default=600, help="sample rows if collecting")
    args = p.parse_args()
    run_pipeline(skip_collect=args.skip_collect, n=args.rows)
