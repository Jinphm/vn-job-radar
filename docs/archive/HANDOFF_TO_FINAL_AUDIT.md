# HANDOFF TO FINAL AUDIT — VN Job Radar

> **Archived process document.** Internal agent handoff from an earlier iteration; describes the repo state at that time, not the current build. Current state: see README.md and CHANGELOG.md.

## Project summary
VN Job Radar — reproducible data project + Streamlit dashboard for entry-level job demand, salary transparency, skills, and industry opportunity scores in Vietnam. **Public root = this folder (`vn-job-radar/`).** Dataset is **synthetic SAMPLE data** this iteration.

## What was built (prior iterations)
- `src/` pipeline: `collect → clean → validate → score → analyze`.
- Sample dataset (600 rows), `industry_scores.csv`, `skill_demand.csv`.
- 5 executed notebooks, docs, reports, tests.
- Streamlit dashboard (multi-tab, polished by Codex UI Agent).

## What was fixed (this Fix-Team iteration — Codex RCT list)
Priority: RCT-001/002/003/009/010, plus 004/008/011/013.
- **RCT-001** git init at public root; `git status` clean; caches cleaned.
- **RCT-002** no NaN scores; neutral `pay_score` for no-salary industries; deterministic rank.
- **RCT-003** provenance fill + validator: enums (work_mode, salary_currency), date parse, skills JSON, disclosed↔salary consistency, PII email+phone, null provenance rejected.
- **RCT-004** single scoring source (dashboard imports `src.scoring.score_industries`).
- **RCT-008** in-repo citation (`docs/sources/vietnam-market-report-2026.md` + report §9 Sources).
- **RCT-009** +20 regression tests. **RCT-010** pinned deps. **RCT-011** artifact cleanup. **RCT-013** changelog.
Full detail: `docs/final_fix_summary.md`, `CHANGELOG.md`.

## How to run
```bash
pip install -r requirements.txt
python -X utf8 -m src.analyze
python -m pytest -q -p no:cacheprovider
streamlit run dashboard/app.py --server.headless true --server.port 8501
```

## Data status
**SAMPLE** — every row `is_sample_data=True`. No real crawl, no fabricated numbers. `collect_real()` is intentionally `NotImplementedError` until `docs/source_log.md` verifies ToS. Sample banner present in README, dashboard header/sidebar, report, limitations.

## Known limitations
Sampling/salary bias, skill undercount, single snapshot (no trend), relative scores, neutral pay_score for no-salary industries. See `docs/limitations.md`.

## Known issues (not fixed this iteration)
- **RCT-005/006/007** (mobile sidebar, chart console warnings, committed screenshot) — **Codex UI Agent** scope.
- **RCT-012** parent-level specs describe aspirational structure; out of public scope.
- Parent `Project/.git` invalid — untouched; public repo is this folder.
Detail: `docs/known_issues.md`.

## Test/check results (verified locally)
- `python -X utf8 -m src.analyze` → PASS.
- `pytest -q -p no:cacheprovider` → **38 passed**.
- `py_compile dashboard/app.py src/*.py` → OK.
- `streamlit run … --headless` → HTTP 200, no exception.
- `git status` (vn-job-radar/) → clean.

## Files to inspect first
1. `src/scoring.py` — NaN fix + single-source scoring.
2. `src/validate_data.py` — expanded validation + PII.
3. `src/clean_data.py` — provenance fill.
4. `tests/test_validation_negative.py`, `tests/test_scoring.py`, `tests/test_release.py`.
5. `dashboard/app.py` (score delegation ~line 410).
6. `CHANGELOG.md`, `docs/final_fix_summary.md`, `docs/known_issues.md`.

## Questions for final auditor
1. Neutral `pay_score=50` for no-salary industries — chấp nhận, hay muốn `0` (penalize) hoặc loại ngành khỏi ranking?
2. Có cần ignore `data/cleaned/*.csv` khỏi git (hiện track sample cleaned) không?
3. Public scope: giữ `docs/sources/vietnam-market-report-2026.md` (65KB) trong repo, hay chỉ trích đoạn?
4. PII phone regex (`+84`/`0` + 8–10 digits) — đủ chặt cho data thật, hay cần mở rộng định dạng?
5. RCT-005/006/007 để Codex UI làm trước khi audit UI, đúng thứ tự chứ?
