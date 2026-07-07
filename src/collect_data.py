"""Collect job posting data.

REAL COLLECTION IS NOT ENABLED. This module generates a realistic but clearly
labelled SAMPLE dataset so the rest of the pipeline, notebooks and dashboard run
end-to-end. Every row is marked `is_sample_data=True`.

To switch to real data: implement `collect_real()` respecting robots.txt / ToS
(see docs/source_log.md), write raw rows to config.RAW_FILE, and set
IS_SAMPLE_DATA_DEFAULT = False in config.py. DO NOT fabricate real numbers here.
"""
from __future__ import annotations

import argparse
import random
from datetime import date, timedelta

import pandas as pd

from . import config
from .utils import get_logger, list_to_skills, write_csv

log = get_logger("collect_data")

# Deterministic sample so the dataset is reproducible.
SEED = 42

INDUSTRIES = {
    "Information Technology": {
        "titles": ["Junior Developer", "Fresher Backend Engineer", "QA Engineer", "Data Analyst Intern"],
        "skills": ["python", "sql", "git", "java", "javascript", "linux", "docker"],
        "salary": (10, 22),
    },
    "Marketing": {
        "titles": ["Marketing Executive", "Content Intern", "Digital Marketing Fresher", "SEO Executive"],
        "skills": ["seo", "content writing", "facebook ads", "google analytics", "canva", "excel"],
        "salary": (8, 15),
    },
    "Sales": {
        "titles": ["Sales Executive", "Telesales", "Business Development Intern", "Account Executive"],
        "skills": ["communication", "crm", "negotiation", "excel", "english"],
        "salary": (7, 14),
    },
    "Finance & Accounting": {
        "titles": ["Accounting Intern", "Junior Accountant", "Finance Analyst Fresher", "Audit Assistant"],
        "skills": ["excel", "accounting", "misa", "sql", "english"],
        "salary": (8, 16),
    },
    "Human Resources": {
        "titles": ["HR Intern", "Recruitment Executive", "C&B Assistant", "HR Generalist Fresher"],
        "skills": ["communication", "excel", "recruitment", "english"],
        "salary": (8, 14),
    },
    "Design": {
        "titles": ["Graphic Design Intern", "UI/UX Fresher", "Junior Designer", "Motion Designer Intern"],
        "skills": ["figma", "photoshop", "illustrator", "canva", "ui design"],
        "salary": (8, 16),
    },
    "Customer Service": {
        "titles": ["Customer Support", "CS Intern", "Call Center Agent", "Client Support Fresher"],
        "skills": ["communication", "english", "crm", "excel"],
        "salary": (7, 12),
    },
    "Logistics": {
        "titles": ["Logistics Coordinator", "Supply Chain Intern", "Warehouse Executive", "Import-Export Fresher"],
        "skills": ["excel", "english", "sql", "logistics"],
        "salary": (8, 15),
    },
}

CITIES = ["Hà Nội", "Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Hải Phòng", "Khác"]
CITY_WEIGHTS = [0.38, 0.42, 0.10, 0.03, 0.03, 0.04]
WORK_MODES = ["onsite", "hybrid", "remote", "unknown"]
WORK_MODE_WEIGHTS = [0.7, 0.15, 0.1, 0.05]
SOURCES = ["sample_generator"]


def _normalize_title(title: str) -> str:
    import unicodedata

    t = unicodedata.normalize("NFD", title.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return " ".join(t.replace("/", " ").split())


def _seniority(title: str) -> str:
    t = title.lower()
    if "intern" in t:
        return "intern"
    if any(k in t for k in ("fresher", "junior", "assistant", "executive", "agent", "coordinator")):
        return "entry"
    return "entry"


def generate_sample(n: int = 600, seed: int = SEED) -> pd.DataFrame:
    """Generate `n` realistic-but-fake entry-level job postings.

    Returns a DataFrame conforming to config.REQUIRED_COLUMNS with
    is_sample_data=True on every row.
    """
    rng = random.Random(seed)
    start = date(2026, 1, 1)
    rows = []
    for i in range(n):
        industry = rng.choice(list(INDUSTRIES))
        spec = INDUSTRIES[industry]
        title = rng.choice(spec["titles"])
        lo, hi = spec["salary"]
        disclosed = rng.random() > 0.35  # ~65% disclose salary
        if disclosed:
            smin = round(rng.uniform(lo, hi - 2), 1)
            smax = round(smin + rng.uniform(2, 5), 1)
        else:
            smin = smax = None
        k = rng.randint(2, min(5, len(spec["skills"])))
        skills = rng.sample(spec["skills"], k)
        posted = start + timedelta(days=rng.randint(0, 180))
        city = rng.choices(CITIES, weights=CITY_WEIGHTS, k=1)[0]
        rows.append(
            {
                "job_id": f"SMP{i:05d}",
                "title": title,
                "title_normalized": _normalize_title(title),
                "industry": industry,
                "seniority": _seniority(title),
                "salary_min": smin,
                "salary_max": smax,
                "salary_currency": "VND",
                "salary_is_disclosed": disclosed,
                "city": city,
                "work_mode": rng.choices(WORK_MODES, weights=WORK_MODE_WEIGHTS, k=1)[0],
                "skills": list_to_skills(skills),
                "exp_years_min": rng.choice([0, 0, 0, 1, 1, 2]),
                "posted_date": posted.isoformat(),
                "source": "sample_generator",
                "scraped_at": "2026-07-07T00:00:00Z",
                "is_sample_data": True,
                "confidence_level": "low",
                "notes": "SAMPLE DATA — synthetic, not real postings. For pipeline/demo only.",
            }
        )
    return pd.DataFrame(rows, columns=config.REQUIRED_COLUMNS)


def collect_real() -> pd.DataFrame:
    """Placeholder for ToS-compliant real collection. Not implemented on purpose."""
    raise NotImplementedError(
        "Real collection not enabled. Verify robots.txt/ToS per source (docs/source_log.md) "
        "before implementing. Until then the pipeline uses generate_sample()."
    )


def main(n: int = 600) -> None:
    df = generate_sample(n)
    out = write_csv(df, config.RAW_FILE)
    log.info("Wrote %d SAMPLE rows -> %s", len(df), out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect (generate sample) job postings.")
    parser.add_argument("-n", "--rows", type=int, default=600, help="number of sample rows")
    args = parser.parse_args()
    main(args.rows)
