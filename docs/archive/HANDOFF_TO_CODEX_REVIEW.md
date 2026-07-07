# Handoff To Codex Review Agent

> **Archived process document.** Internal agent handoff from an earlier iteration; describes the repo state at that time, not the current build. Current state: see README.md and CHANGELOG.md.

Date: 2026-07-07  
Project: VN Job Radar  
Scope: UI/UX dashboard redesign, Streamlit QA, README and handoff docs

## Files Changed

- `dashboard/app.py`
- `.streamlit/config.toml`
- `docs/ui_ux_review_before.md`
- `docs/dashboard_qa.md`
- `README.md`
- `HANDOFF_TO_CODEX_REVIEW.md`

## UI/UX Decisions

- Kept the dashboard as a single Streamlit app to avoid changing repo structure or adding heavy dependencies.
- Added a polished header with project title, value proposition, `SAMPLE` badge, last updated date, row count, and posted-date window.
- Kept sample-data messaging prominent in the header area and sidebar.
- Used sidebar filters for industry, city, seniority, work mode, posted date range, and salary disclosure.
- Made industry, city, and work-mode filters blank by default, where blank means "all", to avoid a cluttered sidebar full of selected chips.
- Defaulted seniority to `entry` + `intern`, matching the current dataset scope.
- Added executive overview cards and top signal cards above the analysis tabs.
- Split the analysis into 8 tabs so each page answers a specific user question.
- Recomputed industry scores from the active filtered rows using the documented formula, while still exposing the pipeline score file in an expander for auditability.
- Used only existing CSV fields and derived columns inside the app. No schema or pipeline logic was changed.
- Replaced deprecated `use_container_width=True` with `width="stretch"` for Streamlit 1.59 compatibility.
- Added `.streamlit/config.toml` and an app-level environment default to disable Streamlit usage stats in restricted local environments.

## Dashboard Tabs

- Overview
- Ranking & Scores
- Salary Benchmark
- Skills Demand
- Trend Explorer
- Data Explorer
- Recommendations
- Methodology & Limitations

## Charts Added Or Improved

- Postings by industry.
- Postings by city.
- Postings by work mode.
- Postings by seniority.
- Relative opportunity score by industry.
- Median salary min, max, and midpoint by industry.
- Top skills in selected data.
- Top skills for a selected focus industry.
- Industry x skill frequency matrix.
- Monthly posting count.
- Monthly comparison for up to two selected industries.

## Tables Added Or Improved

- Filter-aware industry score table.
- Pipeline score file reference table.
- Salary benchmark table with disclosed-posting counts and disclosure rate.
- Industry x skill frequency matrix.
- Pipeline skill-demand reference table.
- Searchable Data Explorer table with curated columns and CSV download.

## Known Issues

- Current dataset is synthetic sample data, not real market evidence.
- Trend Explorer uses `posted_date` distribution, but real trend claims require at least two collection snapshots.
- Mobile responsiveness was considered through Streamlit's responsive layout, but no full mobile QA pass was completed.
- No final screenshot asset was committed; README includes a placeholder path.
- Theme consistency depends partly on the viewer's Streamlit theme. Current custom cards remain readable in the tested dark-mode environment.
- Empty states are implemented, but not every possible empty filter combination was manually browser-tested.

## Areas To Review Carefully

- Whether filter-aware score recomputation should remain in the dashboard or use only `data/final/industry_scores.csv`.
- Whether "blank means all" filter behavior is clear enough for users.
- Salary Benchmark low-sample warning behavior for narrow filters.
- Skill heatmap readability when real data introduces many industries or many skills.
- Data Explorer search behavior and column ordering.
- Dark theme versus light theme screenshot quality for portfolio use.
- Whether README should stay English or be bilingual for the Vietnamese target audience.

## How To Run

```bash
pip install -r requirements.txt
python -m src.analyze
streamlit run dashboard/app.py
```

Open:

```text
http://localhost:8501
```

## Tests And Checks Completed

```bash
python -m py_compile dashboard/app.py
python -m pytest -q -p no:cacheprovider
streamlit run dashboard/app.py --server.headless true --server.port 8501 --server.runOnSave false
```

Results:

- Python syntax passed.
- Test suite passed: 17 passed.
- Streamlit local server started and returned HTTP 200.
- Browser smoke test loaded `VN Job Radar` with no DOM Streamlit exception.
- All 8 tabs were clicked with `exceptionCount = 0`.
- Data Explorer search input accepted `python` with no exception.
- Salary-disclosed checkbox updated filtered rows from 600 to 400 with no exception.

## Review Goal

Confirm the dashboard is truthful, readable, and portfolio-ready while preserving the existing data pipeline and sample-data guardrails.
