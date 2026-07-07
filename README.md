# VN Job Radar

> ## ⚠️ SAMPLE DATA — ENGINEERING DEMO
>
> The shipped dataset is **100% synthetic** (`is_sample_data=True` on every row). This repo demonstrates a complete, tested data pipeline + dashboard — **not real Vietnamese job-market numbers**. Real, ToS-compliant data collection is the documented next step (`docs/source_log.md`).

VN Job Radar is a reproducible data project and Streamlit dashboard for exploring entry-level job demand, salary transparency, skills, and industry opportunity scores in Vietnam.

Current build status: **SAMPLE DATA**. The shipped dataset is synthetic and exists to demonstrate the pipeline, dashboard, and documentation. Do not use the current numbers as real market evidence.

Public framing (GitHub About / LinkedIn / CV wording): see [`docs/PUBLIC_FRAMING.md`](docs/PUBLIC_FRAMING.md).

## Target Users

- Students and fresh graduates comparing entry-level career paths.
- Career advisors and university teams who need a transparent view of job-posting signals.
- Portfolio reviewers who need to see a clean data product with clear limitations.

## Dataset Overview

- 600 synthetic sample postings.
- 8 industries.
- 6 cities.
- 1 collection snapshot.
- Source: `sample_generator`.
- Data status column: `is_sample_data=True` for every current row.

Primary data files:

- `data/final/vn_job_postings.csv`
- `data/final/industry_scores.csv`
- `data/final/skill_demand.csv`

See `docs/data_dictionary.md` for the schema.

## Dashboard Features

- Professional Streamlit layout with a clear header, data status badge, and last-updated date.
- Sidebar filters for industry, city, seniority, work mode, date range, and salary disclosure.
- Executive overview with metric cards, top signal cards, and a cautious recommendation summary.
- Sample data warning shown prominently in the header area and sidebar.
- Filter-aware charts for demand, ranking, salary, skills, and posting-date distribution.
- Searchable Data Explorer with sortable Streamlit tables and CSV download.
- Dedicated methodology and limitations tab rendered from project docs.
- Empty-state handling for filtered data and missing optional files.

## Dashboard Pages And Tabs

1. Overview  
   Postings by industry, city, work mode, and seniority.

2. Ranking & Scores  
   Filter-aware industry score using the documented formula: `0.50 demand + 0.35 pay + 0.15 salary transparency`.

3. Salary Benchmark  
   Median salary min, max, and midpoint by industry, using disclosed salary postings only.

4. Skills Demand  
   Top skills overall, top skills by selected industry, and an industry-skill frequency matrix.

5. Trend Explorer  
   Posting-date distribution and two-industry comparison. The dashboard warns that real trend claims require at least two collection snapshots.

6. Data Explorer  
   Search, inspect, sort, and download filtered rows.

7. Recommendations  
   Cautious action guidance and next steps for moving from sample data to real evidence.

8. Methodology & Limitations  
   Project methodology, limitations, data dictionary, and source log.

## Dashboard Screenshots

Light theme (pinned in `.streamlit/config.toml`), SAMPLE badge visible:

![VN Job Radar dashboard (SAMPLE data)](docs/assets/dashboard_screenshot.png)

Ranking & Scores tab (documented scoring formula, filter-aware):

![Ranking & Scores tab (SAMPLE data)](docs/assets/dashboard_ranking_tab.png)

## How To Run

Người mới hoàn toàn (chưa từng dùng Python/terminal): xem hướng dẫn từng bước bằng tiếng Việt tại [`docs/HUONG_DAN_SU_DUNG.md`](docs/HUONG_DAN_SU_DUNG.md).

Install dependencies:

```bash
pip install -r requirements.txt
```

Build or rebuild the final dataset:

```bash
python -m src.analyze
```

Run tests:

```bash
python -m pytest -q
```

If your environment blocks pytest cache writes, use:

```bash
python -m pytest -q -p no:cacheprovider
```

Run the dashboard:

```bash
streamlit run dashboard/app.py
```

Then open:

```text
http://localhost:8501
```

The repo includes `.streamlit/config.toml` which pins the light theme (consistent screenshots/deploys), hides the developer toolbar for viewers, and disables Streamlit usage statistics.

## Methodology Summary

Pipeline:

```text
collect -> clean -> validate -> score -> final
```

Salary is normalized to million VND per month. Salary analysis uses postings with disclosed salary only. Industry scores are relative to the active dataset and should not be read as absolute market measures.

Detailed methodology: `docs/methodology.md`.

## Limitations

- Current data is synthetic sample data, not real job postings.
- One collection snapshot means the project cannot support real trend claims yet.
- Salary comparisons are biased toward postings that disclose salary.
- Skill extraction is dictionary/sample-driven and does not distinguish must-have from nice-to-have skills.
- Scores are relative rankings inside the current dataset.

Full limitations: `docs/limitations.md`.

## Future UI Improvements

- Add richer chart tooltips with Altair only if the dependency policy allows it.
- Add a real-data readiness banner once ToS-compliant collection is implemented.

## Repo Structure

```text
vn-job-radar/
  dashboard/app.py
  data/final/
  docs/
  notebooks/
  reports/
  src/
  tests/
  README.md
```

## Changelog

See [`CHANGELOG.md`](CHANGELOG.md) for the list of fixes (including the Codex review RCT items).

## Disclaimer

This project is for research, portfolio, and educational use. The current dataset is synthetic sample data and is not official salary, career, or labor-market advice.

## License

Code: MIT. See `LICENSE`.
