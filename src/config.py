"""Central config: paths, constants, schema. No hardcoded absolute paths."""
from __future__ import annotations

from pathlib import Path

# --- Paths (resolved relative to repo root, never absolute machine paths) ---
SRC_DIR = Path(__file__).resolve().parent
ROOT = SRC_DIR.parent

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
CLEANED_DIR = DATA_DIR / "cleaned"
FINAL_DIR = DATA_DIR / "final"

CONFIG_DIR = ROOT / "config"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

RAW_FILE = RAW_DIR / "vn_job_postings_raw.csv"
CLEANED_FILE = CLEANED_DIR / "vn_job_postings_cleaned.csv"
FINAL_FILE = FINAL_DIR / "vn_job_postings.csv"
INDUSTRY_SCORE_FILE = FINAL_DIR / "industry_scores.csv"
SKILL_DEMAND_FILE = FINAL_DIR / "skill_demand.csv"

# --- Dataset schema (must match docs/data_dictionary.md & DATA_SCHEMA.md) ---
REQUIRED_COLUMNS = [
    "job_id",
    "title",
    "title_normalized",
    "industry",
    "seniority",
    "salary_min",
    "salary_max",
    "salary_currency",
    "salary_is_disclosed",
    "city",
    "work_mode",
    "skills",
    "exp_years_min",
    "posted_date",
    "source",
    "scraped_at",
    # provenance columns required by build brief
    "is_sample_data",
    "confidence_level",
    "notes",
]

SENIORITY_ENUM = ["intern", "entry", "mid", "senior", "unknown"]
WORK_MODE_ENUM = ["onsite", "hybrid", "remote", "unknown"]
CURRENCY_ENUM = ["VND", "USD"]
CONFIDENCE_ENUM = ["low", "medium", "high"]

# Salary sanity bounds (million VND / month). Outside -> flagged in validation.
SALARY_MIN_BOUND = 0.0
SALARY_MAX_BOUND = 500.0

# Scoring output range
SCORE_MIN = 0.0
SCORE_MAX = 100.0

# USD -> million VND conversion (fixed; documented in methodology).
# Rate as of 2026-07-07: 1 USD = 26,000 VND -> 0.026 million VND.
USD_TO_MILLION_VND = 0.026
USD_RATE_NOTE = "1 USD = 26,000 VND (fixed, 2026-07-07)"

# IMPORTANT: this project ships SAMPLE data until real collection is done.
IS_SAMPLE_DATA_DEFAULT = True
