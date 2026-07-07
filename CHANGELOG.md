# Changelog

All notable changes to VN Job Radar. Format: [Keep a Changelog](https://keepachangelog.com/).
This project is pre-release; the shipped dataset is **synthetic SAMPLE data**.

## [0.3.0] — 2026-07-07 (Typography system + dark mode)

### Changed
- **New type system** (Vietnamese-friendly): serif display headings
  (Copernicus/Tiempos stack → Source Serif 4 web fallback, weight 400,
  negative letter-spacing), Inter for UI/body, JetBrains Mono for code —
  loaded from Google Fonts with full Vietnamese diacritics. Replaces the
  Arial Black / Times Roman pairing which rendered Vietnamese poorly.
- **Dark mode support with per-mode color audit**: the app now reads
  `st.context.theme.type` and applies a dedicated token set per mode
  (canvas/surface/ink/muted/frame/grid/link/button/title-bar/chart
  backgrounds). Pastel card bodies keep dark ink in both modes; page frame
  and hairlines flip to ivory on dark; links use #9db8ff on dark. Fixes
  text rendering with same-as-background colors in dark mode.
- Removed the pinned `[theme]` from `.streamlit/config.toml` on purpose —
  the app follows the viewer's system light/dark preference and the CSS
  tokens follow the same signal.
- README screenshots re-captured (light, ranking, dark, mobile); added a
  dark-mode screenshot.

## [0.2.0] — 2026-07-07 (Vietnamese UI + retro catalog redesign)

### Changed
- **Dashboard UI fully translated to Vietnamese** (header, filters, tabs, metric
  cards, tables, warnings, buttons, empty states) for the primary audience.
- **Bar charts rebuilt as horizontal Altair charts** — category names read
  horizontally instead of rotated vertical labels; flat per-industry colors,
  1px ink strokes, tooltips, deterministic descending sort. Salary benchmark is
  a grouped horizontal chart (min/mid/max per industry).
- **Retro "catalog" visual redesign**: literal black page frame, black hero
  banner with chunky uppercase display type, rotated yellow SAMPLE sticker
  badge, single red warning panel (red reserved for that panel + theme accent),
  ribbon-style metric/insight cards (white title bar + tinted body, 1px ink
  border, sharp corners), serif body type, classic-blue links, cream sidebar.
- Theme tokens pinned in `.streamlit/config.toml` (light base, red primary,
  serif font). Multiselect placeholders localized ("Tất cả ngành"…).
- README + beginner guide updated to the Vietnamese tab/filter names;
  screenshots re-captured with the new design.

### Unchanged (by design)
- Scoring still imports `score_industries` from `src.scoring` — no second
  formula; the 38-test suite passes unchanged.

## [0.1.0] — 2026-07-07 (Level 4 public release)

First public-ready release. Data status: **SAMPLE** (synthetic). See `docs/RELEASE_NOTES.md`.

### Added
- `docs/PUBLIC_FRAMING.md` — canonical GitHub About / LinkedIn / CV wording,
  LinkedIn post draft, portfolio bullets, Kaggle description template
  (pending real data).
- `docs/RELEASE_NOTES.md` — v0.1.0 release notes.
- Second README screenshot (Ranking & Scores tab); light theme + viewer toolbar
  pinned in `.streamlit/config.toml`.
- `.env.example` placeholder for future ToS-first collection (no secrets).
- ToS-first verification of 4 candidate sources (TopCV, VietnamWorks, JobsGO,
  ITviec) recorded in `docs/source_log.md` with verdicts — all 4 **DENY**
  automated collection; fallback path documented. No crawling performed.

### Changed
- README opens with a prominent SAMPLE DATA / engineering demo banner.
- Doc drift fixed: "dashboard skeleton" wording replaced with the real polished
  8-tab dashboard description everywhere; QA checklist reflects 38 tests/8 tabs.
- Internal agent handoff docs archived to `docs/archive/` with historical notes.
- `data/cleaned/*` no longer tracked — only `data/final/` ships; the pipeline
  regenerates the rest deterministically (reason in `docs/known_issues.md`).
- `docs/future_work.md` roadmap updated with Phase B1 outcome and next steps.

### Fixed
- Test isolation: `test_pipeline_runs_and_validates` now writes pipeline output
  to a temp directory — running pytest no longer overwrites the shipped 600-row
  dataset with the 120-row test run.

## [Unreleased → folded into 0.1.0]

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
