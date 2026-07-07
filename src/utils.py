"""Shared helpers: IO, logging, skill parsing."""
from __future__ import annotations

import json
import logging
from pathlib import Path

import pandas as pd


def get_logger(name: str) -> logging.Logger:
    """Return a module logger with a simple console handler."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def read_csv(path: Path) -> pd.DataFrame:
    """Read a CSV, raising a clear error if missing."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Expected data file not found: {path}. Run the upstream pipeline step first.")
    return pd.read_csv(path)


def write_csv(df: pd.DataFrame, path: Path) -> Path:
    """Write a CSV, creating parent dirs. Returns the path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8")
    return path


def skills_to_list(value) -> list[str]:
    """Parse the `skills` column (JSON list or ';'-joined string) into a list."""
    if isinstance(value, list):
        return value
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    s = str(value).strip()
    if not s:
        return []
    if s.startswith("["):
        try:
            return [str(x).strip().lower() for x in json.loads(s) if str(x).strip()]
        except json.JSONDecodeError:
            pass
    return [p.strip().lower() for p in s.split(";") if p.strip()]


def list_to_skills(items: list[str]) -> str:
    """Serialize a skill list to a stable JSON string for storage."""
    return json.dumps([str(x).strip().lower() for x in items if str(x).strip()], ensure_ascii=False)
