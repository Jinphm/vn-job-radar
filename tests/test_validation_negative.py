"""Negative validation tests (RCT-003)."""
import pandas as pd

from src.clean_data import clean
from src.collect_data import generate_sample
from src.validate_data import validate


def base_df(n=30):
    """A cleaned, passing DataFrame to mutate per test."""
    return clean(generate_sample(n=n, seed=7))


def test_clean_sample_passes():
    assert validate(base_df()) == []


def test_null_provenance_fails():
    df = base_df()
    df["is_sample_data"] = df["is_sample_data"].astype(object)
    df.loc[0, "is_sample_data"] = None
    issues = validate(df)
    assert any("is_sample_data" in i for i in issues)


def test_bad_seniority_enum_fails():
    df = base_df()
    df.loc[0, "seniority"] = "wizard"
    assert any("seniority" in i for i in validate(df))


def test_bad_work_mode_enum_fails():
    df = base_df()
    df.loc[0, "work_mode"] = "teleport"
    assert any("work_mode" in i for i in validate(df))


def test_bad_currency_enum_fails():
    df = base_df()
    df.loc[0, "salary_currency"] = "BTC"
    assert any("salary_currency" in i for i in validate(df))


def test_invalid_posted_date_fails():
    df = base_df()
    df.loc[0, "posted_date"] = "not-a-date"
    assert any("posted_date" in i for i in validate(df))


def test_disclosed_inconsistency_fails():
    df = base_df()
    # Claim disclosed but wipe the salary numbers.
    df.loc[0, "salary_is_disclosed"] = True
    df.loc[0, "salary_min"] = None
    df.loc[0, "salary_max"] = None
    assert any("salary_is_disclosed inconsistent" in i for i in validate(df))


def test_pii_email_fails():
    df = base_df()
    df.loc[0, "title"] = "Recruiter contact hr@company.com"
    assert any("email" in i for i in validate(df))


def test_pii_phone_fails():
    df = base_df()
    df.loc[0, "notes"] = "Call 0912345678 to apply"
    assert any("phone" in i for i in validate(df))


def test_skills_not_json_list_fails():
    df = base_df()
    df.loc[0, "skills"] = "excel, sql"  # not a JSON list string
    assert any("skills not a JSON list" in i for i in validate(df))


def test_salary_out_of_bounds_fails():
    df = base_df()
    df.loc[0, "salary_max"] = 9999.0
    assert any("out of bounds" in i for i in validate(df))
