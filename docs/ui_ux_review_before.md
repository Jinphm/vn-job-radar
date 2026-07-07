# UI/UX Review Before Redesign

> **Historical document.** This review describes the dashboard *before* the redesign. The current dashboard is the polished 8-tab version described in `README.md`.

Date reviewed: 2026-07-07  
Dashboard file reviewed: `dashboard/app.py`  
Data reviewed: `data/final/vn_job_postings.csv`, `industry_scores.csv`, `skill_demand.csv`

## 1. Primary Users

Primary users are Vietnamese students, fresh graduates, and career switchers who need a quick, understandable view of entry-level job demand, salary transparency, and skills to learn.

Secondary users are career advisors, university staff, HR/recruiting teams, and portfolio reviewers who need to understand whether the project is credible and reproducible.

## 2. Core Questions The Dashboard Should Answer

- Which industries have the most visible entry-level demand in the current dataset?
- Which industries disclose salary more often?
- What is the median salary range among postings with disclosed salary?
- Which skills appear most often by industry?
- Which industries rank higher by the documented scoring model?
- What should a student or analyst do next with these results?
- How trustworthy is the data, and what should not be concluded from it?

## 3. Current Flow

The pre-redesign baseline had a simple linear flow: title, sample-data warning, sidebar filters, KPI row, charts, score table, raw data table, and methodology expander.

This is a good baseline, but the flow is not yet portfolio-ready. The user sees charts before the product explains what decision the dashboard supports. Methodology and limitations are hidden at the bottom, while the sample-data status is central to interpreting every number.

## 4. Information Density

The dashboard is not overloaded, but it is under-structured. Several unrelated elements appear in one long page, so the user has to infer whether they are looking at executive summary, ranking, salary exploration, skill analysis, or raw data.

Recommendation: use tabs to separate overview, ranking, salary, skills, data explorer, recommendations, and methodology.

## 5. Metric Cards

Current metric cards are useful but incomplete:

- Total postings is useful.
- Number of industries is useful.
- Salary disclosure rate is useful.
- Median salary is useful only if clearly limited to disclosed salary postings.

Missing metrics:

- Number of cities covered.
- Filtered sample size after sidebar filters.
- Date window / last updated.
- Data status badge.

Metric labels should avoid overstating precision because all current rows are synthetic sample data.

## 6. Filters

Current filters are useful but too limited:

- Industry filter: useful.
- City filter: useful.
- Salary disclosed toggle: useful.

Missing filters:

- Seniority, even though the dataset includes `entry` and `intern`.
- Work mode.
- Posted date range.

Filters also need visible context: selected row count and a clear empty state when filters return no rows.

## 7. Charts

Current chart choices are reasonable but basic:

- Bar chart for postings by industry is appropriate.
- Bar chart for median salary by industry is appropriate.
- Bar chart for top skills is appropriate.

Issues:

- Chart titles do not explicitly answer a question.
- Captions do not explain what to take away or what to avoid concluding.
- Salary charts need to clearly filter to disclosed salary only.
- Ranking table exists, but ranking logic is not explained near the table.
- Trend analysis is absent, even though `posted_date` exists. Because this is a single synthetic snapshot, any trend view must be framed as illustrative only.

## 8. Explanation, Methodology, And Limitations

The current dashboard includes methodology and limitations in an expander, which is good. However, limitations are too hidden for a sample-data project. The redesigned dashboard should surface:

- Sample data warning near the top.
- Sidebar disclaimer.
- Methodology and limitations tab.
- Ranking formula note near the ranking chart/table.

## 9. Sample Data Warning

The warning is necessary and should remain prominent. Current data has `is_sample_data=True` for every row, so the dashboard must label itself as SAMPLE and avoid claiming real market insight.

Recommended wording: "Synthetic sample data for pipeline/dashboard demo. Do not use these numbers as market evidence."

## 10. Recommended Redesign Direction

- Add a polished header with project title, value proposition, status badge, and last updated date.
- Use a sidebar for filters, data source, short methodology note, and disclaimer.
- Add an executive overview with 4-6 metric cards.
- Add top insight cards that are explicitly framed as "within this sample dataset."
- Split analysis into tabs: Overview, Ranking & Scores, Salary Benchmark, Skills Demand, Data Explorer, Recommendations, Methodology & Limitations.
- Use simple charts with short captions and no decorative-only visuals.
- Add empty states for filtered data and missing files.
- Format salaries as million VND/month and percentages consistently.
- Keep all calculations derived from existing columns and existing final CSVs.

## 11. QA Risks To Watch During Redesign

- App must still run with `streamlit run dashboard/app.py`.
- No dependency should be added unless already in `requirements.txt`.
- Filters must not crash when returning zero rows.
- Charts must handle missing score/skill CSVs gracefully.
- Sample data warning must remain visible.
- README must document dashboard features and running instructions.
