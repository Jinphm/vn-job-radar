# Dashboard QA

Date: 2026-07-07  
Dashboard: `dashboard/app.py`  
Data status at QA time: SAMPLE, 600 synthetic rows from `sample_generator`

## Checks Completed

| Check | Result | Notes |
|---|---:|---|
| Python syntax | Pass | `python -m py_compile dashboard/app.py` |
| Pipeline rebuild | Pass | `python -X utf8 -m src.analyze` -> 600 SAMPLE rows |
| Test suite | Pass | `python -m pytest -q -p no:cacheprovider` -> 38 passed |
| Streamlit local run | Pass | `streamlit run dashboard/app.py --server.headless true --server.port 8501 --server.runOnSave false` |
| Browser render smoke | Pass | Page title `VN Job Radar`, `exceptionCount = 0` |
| Sample warning | Pass | `SAMPLE` badge and header warning visible above the fold |
| Sidebar context | Pass | Shows status, filtered rows, source, last updated, scoring note, disclaimer |
| Filter interaction | Pass | Salary-disclosed checkbox updated filtered rows from 600 / 600 to 400 / 600 |
| Search empty-state | Pass | Data Explorer search `zzzz_no_match` showed the expected empty-state message with no exception |
| Mobile 390px | Pass | 390x844 viewport: hero/tabs readable, no horizontal overflow, sidebar does not cover content by default |
| Screenshot asset | Pass | `docs/assets/dashboard_screenshot.png` captured with visible SAMPLE badge/warning |

## Browser Smoke Checklist

- [x] Title `VN Job Radar` displays.
- [x] SAMPLE badge/warning is visible.
- [x] Salary disclosure filter changes filtered rows from 600 to 400.
- [x] Data Explorer empty search shows the empty-state message and no traceback.
- [x] No Streamlit exception appears in the DOM.
- [x] 390px viewport does not have the sidebar covering the content by default.

## Accepted Browser Warnings

During browser smoke, Streamlit/Vega emitted repeated warnings:

- `Scale bindings are currently only supported for scales with unbinned, continuous domains.`
- `Infinite extent for field "count_start"` / `"count_end"`.

These warnings did not produce a Streamlit exception, blank chart, broken filter, or visible user-facing error. `dashboard/app.py` now drops empty/all-null chart data before rendering; the remaining warnings appear to come from Streamlit/Vega chart internals when multiple charts render in hidden tabs.

## UX QA Notes

- Header contains project title, one-line value proposition, data badge, last updated date, row count, and date window.
- Sidebar filters remain scannable; industry/city/work mode can be left blank to include all values.
- Seniority defaults to `entry` + `intern`, matching the current dataset scope.
- Ranking scores stay filter-aware while delegating scoring to `src.scoring.score_industries`.
- Trend Explorer warns that one collection snapshot is not enough for real trend claims.
- Sample data warning is visible in both the header area and sidebar context.

## Remaining Caveats

- Data is synthetic sample data, so all insights remain product-demo signals.
- Mobile QA was limited to a 390x844 smoke pass, not a full device matrix.
- ~~The committed screenshot uses the current local Streamlit theme~~ Resolved 2026-07-07: light theme is pinned in `.streamlit/config.toml` and all committed screenshots were re-captured with it.

## Browser Smoke — Level 4 release (2026-07-07, Chromium headless via Playwright)

- Page title: `VN Job Radar`. PASS.
- Data-status badge: `SAMPLE` visible in header; sidebar shows `Status: SAMPLE`. PASS.
- Salary-disclosure filter: filtered rows change 600/600 -> 400/600 when enabled. PASS.
- Data Explorer with no-match search term: renders empty state, no traceback/exception. PASS.
- Console: 0 error-level messages; 0 page errors. PASS.
- Screenshots re-captured in light theme (desktop 1440x900, Ranking tab, mobile 390x844)
  with the developer toolbar hidden (`toolbarMode = "viewer"`).

## Browser Smoke — v0.2.0 Vietnamese UI + retro redesign (2026-07-07, Chromium headless)

- Page title `VN Job Radar`; hero eyebrow no longer clipped after padding fix. PASS.
- SAMPLE badge: rotated yellow sticker in hero; red warning panel renders. PASS.
- Salary filter "Chỉ tin công khai lương": rows 600/600 -> 400/600. PASS.
- Data Explorer no-match search: Vietnamese empty state, no traceback. PASS.
- All 8 tabs (Tổng quan … Phương pháp & Giới hạn) render; horizontal Altair bars
  show horizontal category labels on Overview/Ranking/Skills; grouped salary chart OK.
- Console: 0 error-level messages, 0 page errors. PASS.
- Screenshots re-captured (desktop 1440x900, Ranking tab, mobile 390x844).
