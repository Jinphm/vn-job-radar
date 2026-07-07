# Changelog

All notable changes to VN Job Radar. Format: [Keep a Changelog](https://keepachangelog.com/).
This project is pre-release; the shipped dataset is **synthetic SAMPLE data**.

## [Unreleased]

### Fixed (Codex Review Team — RCT issues)
- **RCT-001** Repo/release scope: chose `vn-job-radar/` as the public root; initialised a valid git repo here so `git status` runs clean. Planning specs/`.agents`/`.claude` at the parent folder are **out of public scope**. Cleaned `__pycache__`, `.pytest_cache`, `*.pyc` from the working tree.
- **RCT-002** `score_industries()` no longer produces `NaN` scores when an industry has no disclosed salary: `pay_score` falls back to a neutral 50, transparency stays 0, scores remain in `[0,100]`. Ranking is deterministic (score desc, industry name tiebreak).
- **RCT-003** Data provenance & validation hardened:
  - `clean_data` now fills null `is_sample_data` correctly and coerces it to real bool (previous `df.get(...)` left nulls in).
  - `validate_data` now checks: null/invalid `is_sample_data`, enums for `work_mode`/`salary_currency` (added), `salary_is_disclosed` ↔ salary consistency, `posted_date`/`scraped_at` parseability, `skills` is a JSON list string, and PII (email **and** phone) across key text columns.
- **RCT-004** Removed duplicated scoring formula in the dashboard; it now imports `score_industries` from `src.scoring` (single source of truth, still filter-aware).
- **RCT-008** Report macro claim now cites an in-repo source: added `docs/sources/vietnam-market-report-2026.md` and a `## Sources` section in `reports/final_report.md`.
- **RCT-009** Added regression tests: no-salary-industry scoring, null provenance, bad enums, invalid dates, PII email/phone, non-JSON skills, salary bounds, dashboard compile smoke, secrets scan, requirements pin, pipeline run. Suite: **38 passing**.
- **RCT-010** Pinned dependencies (`streamlit>=1.59,<2`, `pandas>=2,<4`, `numpy>=1.24,<3`) so a fresh install reproduces the tested environment.
- **RCT-011** Documented + performed artifact cleanup; added release-checklist step.

### Fixed (Codex UI Agent — dashboard polish)
- **RCT-005** Mobile sidebar polish: changed Streamlit sidebar startup mode to `auto` so narrow viewports can read the hero/content without the sidebar covering the page by default.
- **RCT-006** Chart warning polish: chart render helpers now drop empty/all-null data before calling Streamlit chart APIs; browser smoke results and any accepted warnings are recorded in `docs/dashboard_qa.md`.
- **RCT-007** Portfolio screenshot: replaced the README screenshot placeholder with a real committed dashboard screenshot at `docs/assets/dashboard_screenshot.png`.

### Notes / deferred
- **RCT-012** Parent-level spec docs describe an aspirational structure; they are outside the public root and left as planning artifacts. See `docs/known_issues.md`.
- No real data crawled, no deploy, no repo published this iteration (by instruction).

### Status
Data remains **SAMPLE** (`is_sample_data=True`). Pipeline, tests, and dashboard verified locally.
