"""Clean raw job postings -> cleaned CSV.

Steps: drop exact dup ids, normalize salary bounds, coerce enums, ensure skills
are JSON lists, keep provenance columns. Idempotent; safe to run repeatedly.
"""
from __future__ import annotations

import argparse

import pandas as pd

from . import config
from .utils import get_logger, list_to_skills, read_csv, skills_to_list, write_csv

log = get_logger("clean_data")


def _coerce_enum(series: pd.Series, allowed: list[str], default: str) -> pd.Series:
    return series.where(series.isin(allowed), default)


def _coerce_bool(series: pd.Series, default: bool) -> pd.Series:
    """Coerce a mixed/na series to real bool, filling nulls with `default`."""
    truthy = {"true", "1", "yes", "y", "t"}
    falsy = {"false", "0", "no", "n", "f"}

    def one(v):
        if isinstance(v, bool):
            return v
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return default
        s = str(v).strip().lower()
        if s in truthy:
            return True
        if s in falsy:
            return False
        if s in ("", "nan", "none"):
            return default
        return default

    return series.apply(one).astype(bool)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of the raw postings DataFrame."""
    df = df.copy()

    # 1. Drop duplicate ids (keep first).
    before = len(df)
    df = df.drop_duplicates(subset="job_id", keep="first")
    if len(df) < before:
        log.info("Dropped %d duplicate job_id rows", before - len(df))

    # 2. Enums.
    df["seniority"] = _coerce_enum(df["seniority"].astype(str), config.SENIORITY_ENUM, "unknown")
    df["work_mode"] = _coerce_enum(df["work_mode"].astype(str), config.WORK_MODE_ENUM, "unknown")
    df["salary_currency"] = _coerce_enum(df["salary_currency"].astype(str), config.CURRENCY_ENUM, "VND")

    # 3. Salary: numeric, convert USD -> million VND, enforce max >= min.
    for col in ("salary_min", "salary_max"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    usd = df["salary_currency"] == "USD"
    df.loc[usd, ["salary_min", "salary_max"]] *= config.USD_TO_MILLION_VND
    df.loc[usd, "salary_currency"] = "VND"
    swap = df["salary_min"].notna() & df["salary_max"].notna() & (df["salary_max"] < df["salary_min"])
    df.loc[swap, ["salary_min", "salary_max"]] = df.loc[swap, ["salary_max", "salary_min"]].values

    # 4. salary_is_disclosed consistent with presence of numbers.
    df["salary_is_disclosed"] = df["salary_min"].notna() & df["salary_max"].notna()

    # 5. Skills -> normalized JSON list string.
    df["skills"] = df["skills"].apply(lambda v: list_to_skills(skills_to_list(v)))

    # 6. exp_years_min numeric, clip negatives.
    df["exp_years_min"] = pd.to_numeric(df["exp_years_min"], errors="coerce").clip(lower=0)

    # 7. Provenance. RCT-003: null is_sample_data must NOT slip through.
    #    Fill nulls explicitly, then coerce to a real bool. The previous
    #    `df.get(...)` re-assigned the same null-bearing series and left nulls in.
    if "is_sample_data" not in df.columns:
        df["is_sample_data"] = config.IS_SAMPLE_DATA_DEFAULT
    df["is_sample_data"] = _coerce_bool(df["is_sample_data"], default=config.IS_SAMPLE_DATA_DEFAULT)

    if "confidence_level" not in df.columns:
        df["confidence_level"] = "low"
    df["confidence_level"] = df["confidence_level"].fillna("low")
    df["confidence_level"] = _coerce_enum(df["confidence_level"].astype(str), config.CONFIDENCE_ENUM, "low")

    if "notes" not in df.columns:
        df["notes"] = ""
    df["notes"] = df["notes"].fillna("")

    return df.reset_index(drop=True)


def main() -> None:
    raw = read_csv(config.RAW_FILE)
    cleaned = clean(raw)
    out = write_csv(cleaned, config.CLEANED_FILE)
    log.info("Cleaned %d rows -> %s", len(cleaned), out)


if __name__ == "__main__":
    argparse.ArgumentParser(description="Clean raw job postings.").parse_args()
    main()
