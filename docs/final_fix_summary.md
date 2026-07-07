# Final Fix Summary — VN Job Radar (Fix Team iteration)

## Scope
Sửa repo theo Codex Review issue list (source of truth). Ưu tiên RCT-001, 002, 003, 009, 010. Không crawl data thật, không deploy, không public.

## Fixes applied
| ID | Sev | What changed | Files |
|---|---|---|---|
| RCT-001 | Blocker | Public root = `vn-job-radar/`; `git init` hợp lệ, `git status` sạch; clean cache artifacts | repo root, `.gitignore` |
| RCT-002 | High | Scoring không còn NaN; neutral pay_score=50 khi ngành thiếu lương; rank deterministic | `src/scoring.py` |
| RCT-003 | High | Provenance fill đúng; validator thêm enum/date/skills/bool-consistency/PII email+phone | `src/clean_data.py`, `src/validate_data.py` |
| RCT-004 | Medium | Dashboard dùng chung `score_industries` (một công thức) | `dashboard/app.py`, `src/scoring.py` |
| RCT-008 | Medium | Macro claim có nguồn in-repo | `reports/final_report.md`, `docs/sources/` |
| RCT-009 | Medium | +20 regression tests (negative cases, smoke, secrets) | `tests/` |
| RCT-010 | Medium | Pin dependencies (streamlit>=1.59,<2 …) | `requirements.txt` |
| RCT-011 | Low | Clean pyc/cache + release step | working tree, `docs/release_checklist.md` |
| RCT-013 | Low | Changelog | `CHANGELOG.md`, `docs/changelog.md` |

## Deferred (Codex UI Agent)
RCT-005 (mobile sidebar), RCT-006 (chart console warnings), RCT-007 (screenshot). Xem `docs/known_issues.md`.

## Verification
- `python -X utf8 -m src.analyze` → PASS (600 sample rows, validation clean).
- `python -m pytest -q -p no:cacheprovider` → **38 passed**.
- `python -m py_compile dashboard/app.py src/*.py` → OK.
- `streamlit run dashboard/app.py --server.headless true` → HTTP 200, no exception in logs.
- `git status` at `vn-job-radar/` → runs clean.

## Data status
SAMPLE (`is_sample_data=True`) — unchanged. No real collection, no fabricated numbers.

## Principles honored
No full rewrite; running features preserved; no important files deleted; sample labeling kept in README/dashboard/report/limitations; unresolved items logged in `known_issues.md`; changelog updated.
