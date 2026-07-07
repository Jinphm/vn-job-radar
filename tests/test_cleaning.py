"""Cleaning function tests."""
import pandas as pd

from src import config
from src.clean_data import clean
from src.utils import skills_to_list


def _raw_row(**over):
    base = {
        "job_id": "SMP00001",
        "title": "Junior Dev",
        "title_normalized": "junior dev",
        "industry": "Information Technology",
        "seniority": "entry",
        "salary_min": 10,
        "salary_max": 15,
        "salary_currency": "VND",
        "salary_is_disclosed": True,
        "city": "Hà Nội",
        "work_mode": "onsite",
        "skills": '["python", "sql"]',
        "exp_years_min": 0,
        "posted_date": "2026-01-01",
        "source": "sample_generator",
        "scraped_at": "2026-07-07T00:00:00Z",
        "is_sample_data": True,
        "confidence_level": "low",
        "notes": "sample",
    }
    base.update(over)
    return base


def test_clean_runs_and_keeps_columns():
    df = pd.DataFrame([_raw_row()])
    out = clean(df)
    for col in config.REQUIRED_COLUMNS:
        assert col in out.columns


def test_salary_swap_when_reversed():
    df = pd.DataFrame([_raw_row(salary_min=20, salary_max=10)])
    out = clean(df)
    assert out.loc[0, "salary_min"] <= out.loc[0, "salary_max"]


def test_usd_converted_to_million_vnd():
    df = pd.DataFrame([_raw_row(salary_currency="USD", salary_min=1000, salary_max=1500)])
    out = clean(df)
    assert out.loc[0, "salary_currency"] == "VND"
    assert out.loc[0, "salary_min"] == 1000 * config.USD_TO_MILLION_VND


def test_disclosed_flag_recomputed():
    df = pd.DataFrame([_raw_row(salary_min=None, salary_max=None, salary_is_disclosed=True)])
    out = clean(df)
    assert not out.loc[0, "salary_is_disclosed"]


def test_duplicate_ids_dropped():
    df = pd.DataFrame([_raw_row(), _raw_row()])
    out = clean(df)
    assert len(out) == 1


def test_skills_normalized_to_json_list():
    df = pd.DataFrame([_raw_row(skills="Python; SQL")])
    out = clean(df)
    assert skills_to_list(out.loc[0, "skills"]) == ["python", "sql"]
