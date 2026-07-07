"""Validate a postings DataFrame against the schema. Returns list of issues."""
from __future__ import annotations

import argparse

import pandas as pd

from . import config
from .utils import get_logger, read_csv

log = get_logger("validate_data")

# PII patterns. Email + Vietnamese/international phone (>=9 digits, optional +/0).
EMAIL_RE = r"[\w.+-]+@[\w-]+\.[\w.-]+"
PHONE_RE = r"(?<!\d)(?:\+?84|0)\d{8,10}(?!\d)"
TEXT_COLS_FOR_PII = ("title", "title_normalized", "notes", "source")
BOOL_LIKE_TRUE = {"true", "1", "yes", "y", "t"}
BOOL_LIKE_FALSE = {"false", "0", "no", "n", "f"}


class ValidationError(Exception):
    """Raised when strict validation fails."""


def _as_bool(series: pd.Series) -> pd.Series:
    """Map a column to nullable bool; unknown/na -> pd.NA (so it can be flagged)."""
    def one(v):
        if isinstance(v, bool):
            return v
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return pd.NA
        s = str(v).strip().lower()
        if s in BOOL_LIKE_TRUE:
            return True
        if s in BOOL_LIKE_FALSE:
            return False
        return pd.NA

    return series.apply(one)


def validate(df: pd.DataFrame) -> list[str]:
    """Return a list of human-readable issues. Empty list = passes."""
    issues: list[str] = []

    # Required columns.
    missing = [c for c in config.REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        issues.append(f"Missing required columns: {missing}")
        return issues  # cannot continue meaningfully

    # Unique primary key.
    dup = int(df["job_id"].duplicated().sum())
    if dup:
        issues.append(f"Duplicate job_id count: {dup}")

    # Null checks on hard-required fields (incl. provenance — RCT-003).
    for col in ("job_id", "title", "industry", "city", "source", "scraped_at", "is_sample_data"):
        n = int(df[col].isna().sum())
        if n:
            issues.append(f"Null values in required column '{col}': {n}")

    # Provenance must be a clean bool (RCT-003): no unparseable / null values.
    prov = _as_bool(df["is_sample_data"])
    n_bad_prov = int(prov.isna().sum())
    if n_bad_prov:
        issues.append(f"Non-boolean / null is_sample_data values: {n_bad_prov}")

    # Salary numeric + sanity.
    smin = pd.to_numeric(df["salary_min"], errors="coerce")
    smax = pd.to_numeric(df["salary_max"], errors="coerce")
    both = smin.notna() & smax.notna()
    bad_order = int((both & (smax < smin)).sum())
    if bad_order:
        issues.append(f"Rows with salary_max < salary_min: {bad_order}")
    out_of_bounds = int(
        (smin < config.SALARY_MIN_BOUND).sum() + (smax > config.SALARY_MAX_BOUND).sum()
    )
    if out_of_bounds:
        issues.append(
            f"Salary values out of bounds [{config.SALARY_MIN_BOUND},{config.SALARY_MAX_BOUND}]: {out_of_bounds}"
        )

    # salary_is_disclosed consistency with salary presence (RCT-003).
    disclosed = _as_bool(df["salary_is_disclosed"])
    inconsistent = int(((disclosed == True) & ~both).sum() + ((disclosed == False) & both).sum())  # noqa: E712
    if inconsistent:
        issues.append(f"salary_is_disclosed inconsistent with salary_min/max: {inconsistent}")

    # Enum checks (RCT-003: add work_mode, salary_currency).
    enum_checks = {
        "seniority": config.SENIORITY_ENUM,
        "work_mode": config.WORK_MODE_ENUM,
        "salary_currency": config.CURRENCY_ENUM,
        "confidence_level": config.CONFIDENCE_ENUM,
    }
    for col, allowed in enum_checks.items():
        bad = df[df[col].notna()][col]
        if not bad.astype(str).isin(allowed).all():
            offenders = sorted(set(bad.astype(str)) - set(allowed))
            issues.append(f"Invalid {col} values present: {offenders[:5]}")

    # Date parseability (RCT-003). posted_date may be null; if present must parse.
    for col in ("posted_date", "scraped_at"):
        present = df[df[col].notna()][col]
        if len(present):
            parsed = pd.to_datetime(present, errors="coerce", utc=True, format="mixed")
            n_bad = int(parsed.isna().sum())
            if n_bad:
                issues.append(f"Unparseable {col} values: {n_bad}")

    # scraped_at is required -> must be fully parseable.
    if df["scraped_at"].notna().all():
        if int(pd.to_datetime(df["scraped_at"], errors="coerce", utc=True, format="mixed").isna().sum()):
            issues.append("scraped_at contains unparseable timestamps")

    # skills must be a JSON list string (RCT-003).
    def _bad_skills(v) -> bool:
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return True  # skills is required (may be empty list "[]", not null)
        s = str(v).strip()
        return not (s.startswith("[") and s.endswith("]") and isinstance(_safe_parse(s), list))

    n_bad_skills = int(df["skills"].apply(_bad_skills).sum())
    if n_bad_skills:
        issues.append(f"skills not a JSON list string: {n_bad_skills}")

    # PII guard: email + phone across key text columns (RCT-003).
    for col in TEXT_COLS_FOR_PII:
        if col not in df.columns:
            continue
        text = df[col].astype(str)
        n_email = int(text.str.contains(EMAIL_RE, regex=True, na=False).sum())
        n_phone = int(text.str.contains(PHONE_RE, regex=True, na=False).sum())
        if n_email:
            issues.append(f"Possible PII (email) in '{col}': {n_email}")
        if n_phone:
            issues.append(f"Possible PII (phone) in '{col}': {n_phone}")

    return issues


def _safe_parse(s: str):
    import json

    try:
        return json.loads(s)
    except (json.JSONDecodeError, TypeError):
        return None


def validate_or_raise(df: pd.DataFrame) -> None:
    issues = validate(df)
    if issues:
        raise ValidationError("; ".join(issues))


def main() -> int:
    df = read_csv(config.CLEANED_FILE)
    issues = validate(df)
    if issues:
        for i in issues:
            log.error("VALIDATION: %s", i)
        log.error("Validation FAILED with %d issue(s).", len(issues))
        return 1
    log.info("Validation PASSED on %d rows.", len(df))
    return 0


if __name__ == "__main__":
    argparse.ArgumentParser(description="Validate cleaned job postings.").parse_args()
    raise SystemExit(main())
