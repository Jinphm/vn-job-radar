"""Schema & data integrity tests."""
import pandas as pd
import pytest

from src import config
from src.collect_data import generate_sample
from src.validate_data import validate


@pytest.fixture(scope="module")
def sample_df():
    return generate_sample(n=200, seed=1)


def test_required_columns_present(sample_df):
    for col in config.REQUIRED_COLUMNS:
        assert col in sample_df.columns, f"missing column {col}"


def test_primary_key_unique(sample_df):
    assert sample_df["job_id"].is_unique


def test_no_missing_required_fields(sample_df):
    for col in ("job_id", "title", "industry", "city", "source", "scraped_at"):
        assert sample_df[col].notna().all()


def test_is_sample_flag_true(sample_df):
    assert sample_df["is_sample_data"].all()


def test_validate_passes_on_sample(sample_df):
    assert validate(sample_df) == []


def test_validate_flags_duplicate():
    df = generate_sample(n=50, seed=2)
    dup = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    issues = validate(dup)
    assert any("Duplicate job_id" in i for i in issues)


def test_final_dataset_loads_if_present():
    if config.FINAL_FILE.exists():
        df = pd.read_csv(config.FINAL_FILE)
        assert len(df) > 0
        assert validate(df) == []
