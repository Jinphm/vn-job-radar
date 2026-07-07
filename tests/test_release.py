"""Release-readiness checks (RCT-009/RCT-010/RCT-011)."""
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

from src import analyze, config
from src.validate_data import validate

ROOT = Path(__file__).resolve().parent.parent


def test_pipeline_runs_and_validates(tmp_path, monkeypatch):
    """Exercises README's `python -m src.analyze` path in-process.

    Pipeline output paths are redirected to tmp_path so running the test
    suite never overwrites the shipped dataset in data/ (test isolation).
    """
    monkeypatch.setattr(config, "RAW_FILE", tmp_path / "raw.csv")
    monkeypatch.setattr(config, "CLEANED_FILE", tmp_path / "cleaned.csv")
    monkeypatch.setattr(config, "FINAL_FILE", tmp_path / "final.csv")
    monkeypatch.setattr(config, "INDUSTRY_SCORE_FILE", tmp_path / "industry_scores.csv")
    monkeypatch.setattr(config, "SKILL_DEMAND_FILE", tmp_path / "skill_demand.csv")
    df = analyze.run_pipeline(skip_collect=False, n=120)
    assert len(df) == 120
    assert validate(df) == []
    assert bool(pd.Series(df["is_sample_data"]).astype(bool).all())
    assert (tmp_path / "final.csv").exists()
    assert (tmp_path / "industry_scores.csv").exists()


def test_final_dataset_loads_and_passes():
    if config.FINAL_FILE.exists():
        df = pd.read_csv(config.FINAL_FILE)
        assert len(df) > 0
        assert validate(df) == []


def test_dashboard_app_compiles():
    """Dashboard import/smoke without a Streamlit runtime (RCT-009)."""
    app = ROOT / "dashboard" / "app.py"
    result = subprocess.run(
        [sys.executable, "-m", "py_compile", str(app)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_no_hardcoded_secrets():
    """Scan tracked source/docs for obvious secrets/keys (RCT-009)."""
    patterns = [
        r"AKIA[0-9A-Z]{16}",           # AWS access key
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
        r"sk-[A-Za-z0-9]{20,}",        # OpenAI-style
        r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
    ]
    scan_dirs = ["src", "dashboard", "docs", "tests", "notebooks"]
    offenders = []
    for d in scan_dirs:
        for p in (ROOT / d).rglob("*"):
            if p.suffix not in {".py", ".md", ".ipynb", ".txt", ".toml", ".cfg"}:
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for pat in patterns:
                if re.search(pat, text):
                    offenders.append(f"{p.name}: {pat}")
    assert not offenders, f"Possible secrets: {offenders}"


def test_requirements_pins_streamlit_min():
    req = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert re.search(r"streamlit>=1\.59", req), "streamlit min version not pinned (RCT-010)"
