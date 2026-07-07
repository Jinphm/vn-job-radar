"""VN Job Radar dashboard.

Run locally:
    streamlit run dashboard/app.py
"""
from __future__ import annotations

import html
import json
import os
import sys
from datetime import date
from pathlib import Path
from typing import Iterable

import pandas as pd

os.environ.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")

import streamlit as st

# Make `src` importable when run via `streamlit run`.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import config  # noqa: E402
from src.scoring import score_industries  # noqa: E402


st.set_page_config(
    page_title="VN Job Radar",
    layout="wide",
    initial_sidebar_state="auto",
)

DISCLAIMER = (
    "Synthetic sample data for product and pipeline demo. "
    "Do not use the current numbers as market evidence."
)
FOOTER_DISCLAIMER = (
    "Figures are estimated from job-posting data and are not official career, "
    "salary, or labor-market advice."
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1280px;
            padding-top: 1.25rem;
            padding-bottom: 2rem;
        }
        .hero {
            background: linear-gradient(135deg, #ffffff 0%, #eefbf7 100%);
            border: 1px solid #d7e6e2;
            border-radius: 8px;
            padding: 1.35rem 1.5rem;
            margin-bottom: 1rem;
        }
        .eyebrow {
            color: #0f766e;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.25rem;
        }
        .hero h1 {
            color: #111827;
            font-size: 2.15rem;
            line-height: 1.15;
            margin: 0 0 0.35rem;
        }
        .hero p {
            color: #374151;
            font-size: 1.02rem;
            margin: 0 0 0.85rem;
            max-width: 860px;
        }
        .badge-row {
            align-items: center;
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        .badge, .pill {
            border-radius: 999px;
            display: inline-block;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 0.28rem 0.65rem;
        }
        .badge.sample {
            background: #fff7ed;
            border: 1px solid #fdba74;
            color: #9a3412;
        }
        .badge.real {
            background: #ecfdf5;
            border: 1px solid #86efac;
            color: #166534;
        }
        .badge.mixed {
            background: #fefce8;
            border: 1px solid #fde047;
            color: #854d0e;
        }
        .pill {
            background: #f4f7f6;
            border: 1px solid #dbe5e2;
            color: #374151;
        }
        .metric-card, .insight-card, .rec-card {
            background: #ffffff;
            border: 1px solid #dfe7e4;
            border-radius: 8px;
            box-shadow: 0 1px 2px rgba(17, 24, 39, 0.04);
            height: 100%;
            padding: 1rem;
        }
        .metric-label {
            color: #4b5563;
            font-size: 0.82rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }
        .metric-value {
            color: #111827;
            font-size: 1.55rem;
            font-weight: 800;
            line-height: 1.1;
            margin-bottom: 0.25rem;
        }
        .metric-help, .card-body {
            color: #5b6570;
            font-size: 0.84rem;
            line-height: 1.42;
        }
        .card-title {
            color: #111827;
            font-size: 0.96rem;
            font-weight: 800;
            margin-bottom: 0.4rem;
        }
        .summary-callout {
            background: #f5fbf8;
            border: 1px solid #cfe8df;
            border-radius: 8px;
            color: #163d35;
            line-height: 1.48;
            margin: 0.75rem 0 1.1rem;
            padding: 0.9rem 1rem;
        }
        .small-note {
            color: #5b6570;
            font-size: 0.84rem;
            line-height: 1.45;
        }
        div[data-testid="stTabs"] button p {
            font-weight: 700;
        }
        section[data-testid="stSidebar"] .small-note {
            color: #4b5563;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def file_mtime(path: Path) -> float | None:
    return path.stat().st_mtime if path.exists() else None


@st.cache_data(show_spinner=False)
def load_data(
    final_mtime: float | None,
    score_mtime: float | None,
    skill_mtime: float | None,
) -> tuple[pd.DataFrame | None, pd.DataFrame | None, pd.DataFrame | None]:
    del final_mtime, score_mtime, skill_mtime
    if not config.FINAL_FILE.exists():
        return None, None, None

    jobs = pd.read_csv(config.FINAL_FILE)
    industry_scores = (
        pd.read_csv(config.INDUSTRY_SCORE_FILE)
        if config.INDUSTRY_SCORE_FILE.exists()
        else None
    )
    skill_demand = (
        pd.read_csv(config.SKILL_DEMAND_FILE)
        if config.SKILL_DEMAND_FILE.exists()
        else None
    )
    return jobs, industry_scores, skill_demand


def coerce_bool(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series.fillna(False)
    return series.astype(str).str.strip().str.lower().isin({"true", "1", "yes", "y"})


def prepare_jobs(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    for col in ("salary_min", "salary_max", "exp_years_min"):
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")

    for col in ("salary_is_disclosed", "is_sample_data"):
        if col in out.columns:
            out[col] = coerce_bool(out[col])

    if {"salary_min", "salary_max"}.issubset(out.columns):
        out["salary_mid"] = out[["salary_min", "salary_max"]].mean(axis=1)
    else:
        out["salary_mid"] = pd.NA

    if "posted_date" in out.columns:
        out["posted_date"] = pd.to_datetime(out["posted_date"], errors="coerce")

    if "scraped_at" in out.columns:
        out["scraped_at_dt"] = pd.to_datetime(out["scraped_at"], errors="coerce", utc=True)

    return out


def parse_skills(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if not isinstance(value, str) or not value.strip():
        return []
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return []
    if not isinstance(parsed, list):
        return []
    return [str(item).strip() for item in parsed if str(item).strip()]


def sorted_options(series: pd.Series) -> list[str]:
    return sorted([str(value) for value in series.dropna().unique()])


def get_data_status(jobs: pd.DataFrame) -> tuple[str, str, str]:
    if "is_sample_data" not in jobs.columns or jobs.empty:
        return "Unknown", "mixed", "Unknown"

    sample = coerce_bool(jobs["is_sample_data"])
    if sample.all():
        return "Sample data", "sample", "SAMPLE"
    if sample.any():
        return "Mixed data", "mixed", "MIXED"
    return "Real data", "real", "REAL"


def format_int(value: int | float) -> str:
    return f"{int(value):,}"


def format_pct(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value) * 100:.0f}%"


def format_score(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value):.1f}"


def format_salary(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value):,.1f}M VND/mo"


def format_salary_range(row: pd.Series) -> str:
    if not bool(row.get("salary_is_disclosed", False)):
        return "Not disclosed"
    lo = row.get("salary_min")
    hi = row.get("salary_max")
    if pd.isna(lo) and pd.isna(hi):
        return "Not disclosed"
    if pd.isna(lo):
        return f"Up to {float(hi):.1f}M"
    if pd.isna(hi):
        return f"From {float(lo):.1f}M"
    return f"{float(lo):.1f}-{float(hi):.1f}M"


def date_span(df: pd.DataFrame) -> str:
    if "posted_date" not in df.columns:
        return "N/A"
    dates = df["posted_date"].dropna()
    if dates.empty:
        return "N/A"
    return f"{dates.min().date()} to {dates.max().date()}"


def compact_date_span(df: pd.DataFrame) -> str:
    if "posted_date" not in df.columns:
        return "N/A"
    dates = df["posted_date"].dropna()
    if dates.empty:
        return "N/A"
    start = dates.min()
    end = dates.max()
    if start.year == end.year:
        return f"{start.strftime('%b')} - {end.strftime('%b %Y')}"
    return f"{start.strftime('%b %Y')} - {end.strftime('%b %Y')}"


def last_updated(jobs: pd.DataFrame) -> str:
    if "scraped_at_dt" in jobs.columns:
        scraped = jobs["scraped_at_dt"].dropna()
        if not scraped.empty:
            return str(scraped.max().date())
    if "posted_date" in jobs.columns:
        posted = jobs["posted_date"].dropna()
        if not posted.empty:
            return str(posted.max().date())
    return "Unknown"


def read_doc(name: str) -> str:
    path = ROOT / "docs" / name
    if not path.exists():
        return f"`docs/{name}` is missing."
    return path.read_text(encoding="utf-8")


def render_header(jobs: pd.DataFrame) -> None:
    status_text, status_class, status_short = get_data_status(jobs)
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">Vietnam entry-level labor market</div>
            <h1>VN Job Radar</h1>
            <p>
                A clean decision dashboard for exploring job demand, salary
                transparency, skills, and opportunity scores from a reproducible
                job-posting dataset.
            </p>
            <div class="badge-row">
                <span class="badge {status_class}">{html.escape(status_short)}</span>
                <span class="pill">Last updated: {html.escape(last_updated(jobs))}</span>
                <span class="pill">Rows: {format_int(len(jobs))}</span>
                <span class="pill">Date window: {html.escape(date_span(jobs))}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if status_text == "Sample data":
        st.warning(
            "Data status: SAMPLE. All current rows are synthetic records from "
            "`sample_generator`, intended for dashboard and pipeline demo only. "
            "Do not interpret the current numbers as real market findings."
        )
    elif status_text == "Mixed data":
        st.warning(
            "Data status: MIXED. Some rows are marked as sample data. Interpret "
            "metrics only after checking row-level provenance."
        )


def render_metric_cards(metrics: Iterable[tuple[str, str, str]]) -> None:
    metric_list = list(metrics)
    for start in range(0, len(metric_list), 3):
        cols = st.columns(min(3, len(metric_list) - start))
        for col, (label, value, note) in zip(cols, metric_list[start : start + 3]):
            col.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{html.escape(label)}</div>
                    <div class="metric-value">{html.escape(value)}</div>
                    <div class="metric-help">{html.escape(note)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if start + 3 < len(metric_list):
            st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)


def render_cards(cards: list[tuple[str, str]]) -> None:
    if not cards:
        return
    cols = st.columns(min(len(cards), 4))
    for col, (title, body) in zip(cols, cards):
        col.markdown(
            f"""
            <div class="insight-card">
                <div class="card-title">{html.escape(title)}</div>
                <div class="card-body">{html.escape(body)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# RCT-004: scoring formula lives in exactly one place (src.scoring). The
# dashboard is filter-aware because score_industries() scores whatever subset
# it is handed.
def compute_industry_scores(df: pd.DataFrame) -> pd.DataFrame:
    return score_industries(df)


def build_skills_long(df: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, str]] = []
    if "skills" not in df.columns:
        return pd.DataFrame(columns=["job_id", "industry", "skill"])

    for _, row in df.iterrows():
        for skill in parse_skills(row.get("skills")):
            rows.append(
                {
                    "job_id": str(row.get("job_id", "")),
                    "industry": str(row.get("industry", "Unknown")),
                    "skill": skill,
                }
            )
    return pd.DataFrame(rows, columns=["job_id", "industry", "skill"])


def render_bar_chart(series: pd.Series, title: str, caption: str, height: int = 300) -> None:
    st.markdown(f"**{title}**")
    chart_data = series.dropna()
    if chart_data.empty:
        st.info("Not enough data for this chart after filters.")
        return
    st.bar_chart(chart_data, height=height, width="stretch")
    st.caption(caption)


def render_line_chart(series_or_frame: pd.Series | pd.DataFrame, title: str, caption: str) -> None:
    st.markdown(f"**{title}**")
    if isinstance(series_or_frame, pd.DataFrame):
        chart_data = series_or_frame.dropna(how="all")
    else:
        chart_data = series_or_frame.dropna()
    if chart_data.empty:
        st.info("Not enough date data for this chart after filters.")
        return
    st.line_chart(chart_data, height=300, width="stretch")
    st.caption(caption)


def filter_jobs(jobs: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    industries = sorted_options(jobs["industry"])
    cities = sorted_options(jobs["city"])
    seniorities = sorted_options(jobs["seniority"])
    work_modes = sorted_options(jobs["work_mode"])

    default_seniority = [s for s in ["entry", "intern"] if s in seniorities] or seniorities

    with st.sidebar:
        st.header("Filters")
        st.caption("Leave a filter blank to include all values.")
        selected_industries = st.multiselect("Industry", industries, default=[])
        selected_cities = st.multiselect("City", cities, default=[])
        selected_seniority = st.multiselect(
            "Seniority",
            seniorities,
            default=default_seniority,
        )
        selected_work_modes = st.multiselect("Work mode", work_modes, default=[])

        date_value: tuple[date, date] | date | tuple[()] | None = None
        if "posted_date" in jobs.columns and jobs["posted_date"].notna().any():
            posted = jobs["posted_date"].dropna()
            date_value = st.date_input(
                "Posted date range",
                value=(posted.min().date(), posted.max().date()),
                min_value=posted.min().date(),
                max_value=posted.max().date(),
            )

        only_disclosed = st.checkbox("Only salary-disclosed postings", value=False)

    mask = pd.Series(True, index=jobs.index)
    if selected_industries:
        mask = mask & jobs["industry"].astype(str).isin(selected_industries)
    if selected_cities:
        mask = mask & jobs["city"].astype(str).isin(selected_cities)
    if selected_seniority:
        mask = mask & jobs["seniority"].astype(str).isin(selected_seniority)
    if selected_work_modes:
        mask = mask & jobs["work_mode"].astype(str).isin(selected_work_modes)
    filtered = jobs[mask].copy()

    if only_disclosed and "salary_is_disclosed" in filtered.columns:
        filtered = filtered[filtered["salary_is_disclosed"]]

    if date_value and "posted_date" in filtered.columns:
        if isinstance(date_value, tuple) and len(date_value) == 2:
            start_date, end_date = date_value
        elif isinstance(date_value, date):
            start_date = end_date = date_value
        else:
            start_date = end_date = None
        if start_date and end_date:
            posted_dates = filtered["posted_date"].dt.date
            filtered = filtered[(posted_dates >= start_date) & (posted_dates <= end_date)]

    filter_state: dict[str, object] = {
        "industries": selected_industries,
        "cities": selected_cities,
        "seniority": selected_seniority,
        "work_modes": selected_work_modes,
        "only_disclosed": only_disclosed,
        "date_value": date_value,
    }
    return filtered, filter_state


def render_sidebar_context(jobs: pd.DataFrame, filtered: pd.DataFrame) -> None:
    status_text, _, status_short = get_data_status(jobs)
    source_counts = jobs["source"].value_counts().to_dict() if "source" in jobs.columns else {}
    sources = ", ".join(f"{source} ({count})" for source, count in source_counts.items()) or "N/A"

    with st.sidebar:
        st.divider()
        st.subheader("Data context")
        st.markdown(f"**Status:** {status_short}")
        st.markdown(f"**Filtered rows:** {format_int(len(filtered))} / {format_int(len(jobs))}")
        st.markdown(f"**Source:** `{sources}`")
        st.markdown(f"**Last updated:** {last_updated(jobs)}")
        st.markdown(
            '<p class="small-note">Score formula: 0.50 demand + 0.35 pay + '
            "0.15 salary transparency. Scores are relative to the selected data.</p>",
            unsafe_allow_html=True,
        )
        if status_text != "Real data":
            st.warning(DISCLAIMER)
        else:
            st.info(FOOTER_DISCLAIMER)


def overview_metrics(filtered: pd.DataFrame) -> list[tuple[str, str, str]]:
    disclosed = filtered[filtered["salary_is_disclosed"]]
    median_salary = disclosed["salary_mid"].median() if not disclosed.empty else pd.NA
    median_value = "N/A" if pd.isna(median_salary) else f"{float(median_salary):.1f}M"
    return [
        ("Filtered postings", format_int(len(filtered)), "Rows after sidebar filters"),
        ("Industries", format_int(filtered["industry"].nunique()), "Distinct sectors"),
        ("Cities", format_int(filtered["city"].nunique()), "Distinct locations"),
        (
            "Salary disclosed",
            format_pct(filtered["salary_is_disclosed"].mean() if len(filtered) else None),
            "Share with salary range",
        ),
        ("Median salary", median_value, "M VND/mo, disclosed only"),
        ("Date window", compact_date_span(filtered), date_span(filtered)),
    ]


def insight_cards(
    filtered: pd.DataFrame,
    score_df: pd.DataFrame,
    skills_long: pd.DataFrame,
    sample: bool,
) -> list[tuple[str, str]]:
    cards: list[tuple[str, str]] = []

    industry_counts = filtered["industry"].value_counts()
    if not industry_counts.empty:
        top_industry = str(industry_counts.index[0])
        share = industry_counts.iloc[0] / len(filtered)
        cards.append(
            (
                "Largest segment",
                f"{top_industry} has {industry_counts.iloc[0]:,} postings ({share:.0%}) in the selected data.",
            )
        )

    if not score_df.empty:
        top_score = score_df.iloc[0]
        cards.append(
            (
                "Highest relative score",
                f"{top_score['industry']} ranks first with score {top_score['score']:.1f}/100 under the documented formula.",
            )
        )

    if not skills_long.empty:
        skill_counts = skills_long.groupby("skill")["job_id"].nunique().sort_values(ascending=False)
        top_skill = str(skill_counts.index[0])
        cards.append(
            (
                "Most frequent skill",
                f"{top_skill} appears in {skill_counts.iloc[0]:,} selected postings.",
            )
        )

    disclosure_rate = filtered["salary_is_disclosed"].mean() if len(filtered) else pd.NA
    if pd.notna(disclosure_rate):
        cards.append(
            (
                "Salary transparency",
                f"{disclosure_rate:.0%} of selected postings disclose salary ranges.",
            )
        )

    if sample:
        cards.append(
            (
                "Interpretation guardrail",
                "All current rows are synthetic, so treat these cards as product-demo signals only.",
            )
        )

    return cards[:4]


def render_footer() -> None:
    st.caption(FOOTER_DISCLAIMER)


inject_css()

jobs_raw, industry_scores_raw, skill_demand_raw = load_data(
    file_mtime(config.FINAL_FILE),
    file_mtime(config.INDUSTRY_SCORE_FILE),
    file_mtime(config.SKILL_DEMAND_FILE),
)

if jobs_raw is None:
    st.error(
        "No final dataset found. Run `python -m src.analyze` first to generate "
        "`data/final/vn_job_postings.csv`."
    )
    st.stop()

jobs = prepare_jobs(jobs_raw)
industry_scores = industry_scores_raw.copy() if industry_scores_raw is not None else None
skill_demand = skill_demand_raw.copy() if skill_demand_raw is not None else None

render_header(jobs)
filtered_jobs, filters = filter_jobs(jobs)
render_sidebar_context(jobs, filtered_jobs)

if filtered_jobs.empty:
    st.info(
        "No rows match the current filters. Widen the sidebar filters to continue."
    )
    render_footer()
    st.stop()

dynamic_scores = compute_industry_scores(filtered_jobs)
skills_long = build_skills_long(filtered_jobs)
is_sample = get_data_status(jobs)[2] != "REAL"

st.subheader("Executive Overview")
render_metric_cards(overview_metrics(filtered_jobs))
st.markdown("#### Top Signals")
render_cards(insight_cards(filtered_jobs, dynamic_scores, skills_long, is_sample))
st.markdown(
    """
    <div class="summary-callout">
        <strong>Recommendation summary:</strong>
        use this dashboard to shortlist industries, compare salary transparency,
        and identify recurring skills. Because the current dataset is sample data,
        validate every pattern with real postings before making decisions.
    </div>
    """,
    unsafe_allow_html=True,
)

tabs = st.tabs(
    [
        "Overview",
        "Ranking & Scores",
        "Salary Benchmark",
        "Skills Demand",
        "Trend Explorer",
        "Data Explorer",
        "Recommendations",
        "Methodology & Limitations",
    ]
)

with tabs[0]:
    st.subheader("Overview")
    st.write(
        "This page answers: where does the selected dataset show the most postings, "
        "and how is the sample distributed by city and work mode?"
    )
    col1, col2 = st.columns(2)
    with col1:
        render_bar_chart(
            filtered_jobs["industry"].value_counts().head(15),
            "Postings by industry",
            "Counts are based on the current sidebar filters.",
        )
    with col2:
        render_bar_chart(
            filtered_jobs["city"].value_counts().head(10),
            "Postings by city",
            "Use this to spot location concentration in the selected sample.",
        )

    col3, col4 = st.columns(2)
    with col3:
        render_bar_chart(
            filtered_jobs["work_mode"].value_counts(),
            "Postings by work mode",
            "Work mode is normalized to onsite, hybrid, remote, or unknown.",
            height=260,
        )
    with col4:
        render_bar_chart(
            filtered_jobs["seniority"].value_counts(),
            "Postings by seniority",
            "Current sample data is focused on intern and entry-level roles.",
            height=260,
        )
    render_footer()

with tabs[1]:
    st.subheader("Ranking & Scores")
    st.write(
        "This page answers: which industries rank higher after combining demand, "
        "median pay, and salary transparency?"
    )
    st.info(
        "Score formula: 0.50 demand + 0.35 pay + 0.15 salary transparency. "
        "Scores are relative to the currently selected data, not absolute market measures."
    )

    if dynamic_scores.empty:
        st.info("Not enough data to compute industry scores after filters.")
    else:
        score_chart = dynamic_scores.set_index("industry")["score"].sort_values(ascending=False)
        render_bar_chart(
            score_chart,
            "Relative opportunity score by industry",
            "Higher scores combine more postings, higher median disclosed salary, and better salary disclosure.",
            height=340,
        )
        score_table = dynamic_scores.copy()
        score_table["disclosure_rate"] = score_table["disclosure_rate"] * 100
        st.dataframe(
            score_table,
            hide_index=True,
            width="stretch",
            column_config={
                "rank": st.column_config.NumberColumn("Rank", format="%d"),
                "industry": "Industry",
                "n_postings": st.column_config.NumberColumn("Postings", format="%d"),
                "median_salary": st.column_config.NumberColumn("Median salary", format="%.1fM"),
                "disclosure_rate": st.column_config.ProgressColumn(
                    "Salary disclosed",
                    format="%.0f%%",
                    min_value=0,
                    max_value=100,
                ),
                "demand_score": st.column_config.NumberColumn("Demand score", format="%.1f"),
                "pay_score": st.column_config.NumberColumn("Pay score", format="%.1f"),
                "transparency_score": st.column_config.NumberColumn("Transparency", format="%.1f"),
                "score": st.column_config.NumberColumn("Score", format="%.1f"),
            },
        )

    if industry_scores is not None:
        with st.expander("Pipeline score file reference"):
            st.caption(
                "`data/final/industry_scores.csv` is shown below for auditability. "
                "The chart above recomputes scores from the current filters."
            )
            st.dataframe(industry_scores, hide_index=True, width="stretch")
    render_footer()

with tabs[2]:
    st.subheader("Salary Benchmark")
    st.write(
        "This page answers: among postings with disclosed salary, what salary ranges "
        "are visible by industry?"
    )
    disclosed_jobs = filtered_jobs[
        filtered_jobs["salary_is_disclosed"] & filtered_jobs["salary_mid"].notna()
    ].copy()

    if disclosed_jobs.empty:
        st.info("No salary-disclosed postings match the current filters.")
    else:
        salary_summary = (
            disclosed_jobs.groupby("industry")
            .agg(
                n_disclosed=("job_id", "count"),
                median_min=("salary_min", "median"),
                median_max=("salary_max", "median"),
                median_mid=("salary_mid", "median"),
            )
            .reset_index()
        )
        disclosure = (
            filtered_jobs.groupby("industry")["salary_is_disclosed"]
            .mean()
            .rename("disclosure_rate")
            .reset_index()
        )
        salary_summary = salary_summary.merge(disclosure, on="industry", how="left")
        salary_summary = salary_summary.sort_values("median_mid", ascending=False)

        low_n = salary_summary[salary_summary["n_disclosed"] < 20]["industry"].tolist()
        if low_n:
            st.warning(
                "Small salary sample for: "
                + ", ".join(low_n)
                + ". Treat groups with fewer than 20 disclosed postings as directional only."
            )

        salary_chart = salary_summary.set_index("industry")[
            ["median_min", "median_max", "median_mid"]
        ]
        st.markdown("**Median salary range by industry**")
        st.bar_chart(salary_chart, height=340, width="stretch")
        st.caption(
            "Salary values are in million VND per month and use disclosed postings only."
        )

        salary_table = salary_summary.copy()
        salary_table["disclosure_rate"] = salary_table["disclosure_rate"] * 100
        st.dataframe(
            salary_table,
            hide_index=True,
            width="stretch",
            column_config={
                "industry": "Industry",
                "n_disclosed": st.column_config.NumberColumn("Disclosed postings", format="%d"),
                "median_min": st.column_config.NumberColumn("Median min", format="%.1fM"),
                "median_max": st.column_config.NumberColumn("Median max", format="%.1fM"),
                "median_mid": st.column_config.NumberColumn("Median midpoint", format="%.1fM"),
                "disclosure_rate": st.column_config.ProgressColumn(
                    "Disclosure rate",
                    format="%.0f%%",
                    min_value=0,
                    max_value=100,
                ),
            },
        )
    render_footer()

with tabs[3]:
    st.subheader("Skills Demand")
    st.write(
        "This page answers: which skills appear most often in selected postings, "
        "overall and within a chosen industry?"
    )

    if skills_long.empty:
        st.info("No skill data is available after filters.")
    else:
        total_jobs = max(filtered_jobs["job_id"].nunique(), 1)
        skill_counts = (
            skills_long.groupby("skill")["job_id"]
            .nunique()
            .sort_values(ascending=False)
            .rename("postings")
        )
        skill_summary = skill_counts.reset_index()
        skill_summary["share_of_filtered_jobs"] = skill_summary["postings"] / total_jobs

        col1, col2 = st.columns([1.15, 0.85])
        with col1:
            render_bar_chart(
                skill_counts.head(20),
                "Top skills in selected data",
                "Counts represent postings that mention each normalized skill.",
                height=360,
            )
        with col2:
            industry_options = sorted_options(filtered_jobs["industry"])
            default_industry = (
                filtered_jobs["industry"].value_counts().index[0]
                if len(filtered_jobs)
                else industry_options[0]
            )
            selected_skill_industry = st.selectbox(
                "Focus industry",
                industry_options,
                index=industry_options.index(default_industry),
            )
            industry_skill_counts = (
                skills_long[skills_long["industry"] == selected_skill_industry]
                .groupby("skill")["job_id"]
                .nunique()
                .sort_values(ascending=False)
            )
            render_bar_chart(
                industry_skill_counts.head(12),
                f"Top skills: {selected_skill_industry}",
                "Use this as a sample-based learning shortlist, not a definitive curriculum.",
                height=310,
            )

        st.markdown("**Industry x skill frequency**")
        top_skill_names = skill_counts.head(12).index.tolist()
        heatmap_counts = (
            skills_long[skills_long["skill"].isin(top_skill_names)]
            .pivot_table(
                index="industry",
                columns="skill",
                values="job_id",
                aggfunc="nunique",
                fill_value=0,
            )
            .sort_index()
        )
        industry_totals = filtered_jobs.groupby("industry")["job_id"].nunique()
        heatmap_share = heatmap_counts.div(industry_totals, axis=0).fillna(0)
        st.dataframe(
            heatmap_share.style.background_gradient(cmap="Greens", axis=None).format("{:.0%}"),
            width="stretch",
        )
        st.caption("Cells show share of postings in that industry mentioning each skill.")

        csv = skill_summary.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered skill summary CSV",
            data=csv,
            file_name="vn_job_radar_skill_summary_filtered.csv",
            mime="text/csv",
        )

        if skill_demand is not None:
            with st.expander("Pipeline skill demand file reference"):
                st.caption("Raw output from `data/final/skill_demand.csv`.")
                st.dataframe(skill_demand, hide_index=True, width="stretch")
    render_footer()

with tabs[4]:
    st.subheader("Trend Explorer")
    st.write(
        "This page answers: how are posting dates distributed in the selected data? "
        "Because the current dataset has one collection snapshot, this is not a real trend claim."
    )

    unique_snapshots = (
        filtered_jobs["scraped_at_dt"].dropna().dt.date.nunique()
        if "scraped_at_dt" in filtered_jobs.columns
        else 0
    )
    if unique_snapshots < 2:
        st.info(
            "Only one collection snapshot is available. Use this as an illustrative "
            "posting-date distribution; real trend analysis needs two or more collection periods."
        )

    dated = filtered_jobs.dropna(subset=["posted_date"]).copy()
    if dated.empty:
        st.info("No valid posted dates are available after filters.")
    else:
        dated["posted_month"] = dated["posted_date"].dt.to_period("M").dt.to_timestamp()
        monthly = dated.groupby("posted_month")["job_id"].count().rename("postings")
        render_line_chart(
            monthly,
            "Monthly posting count",
            "Counts use `posted_date` from the selected rows.",
        )

        industries_for_compare = dated["industry"].value_counts().index.tolist()
        default_compare = industries_for_compare[:2]
        selected_compare = st.multiselect(
            "Compare industries by month",
            industries_for_compare,
            default=default_compare,
        )
        if len(selected_compare) > 2:
            st.warning("Showing the first two selected industries to keep the comparison readable.")
            selected_compare = selected_compare[:2]

        if selected_compare:
            compare = dated[dated["industry"].isin(selected_compare)]
            compare_pivot = (
                compare.pivot_table(
                    index="posted_month",
                    columns="industry",
                    values="job_id",
                    aggfunc="count",
                    fill_value=0,
                )
                .sort_index()
            )
            render_line_chart(
                compare_pivot,
                "Monthly comparison",
                "Side-by-side comparison is useful only after real multi-period data is collected.",
            )
    render_footer()

with tabs[5]:
    st.subheader("Data Explorer")
    st.write(
        "This page answers: which rows sit behind the metrics, and can they be audited quickly?"
    )

    search = st.text_input(
        "Search title, industry, city, work mode, seniority, or skills",
        value="",
        placeholder="Try: python, marketing, remote, Hanoi",
    )
    table_df = filtered_jobs.copy()
    if search.strip():
        needle = search.strip().lower()
        search_cols = ["title", "industry", "city", "work_mode", "seniority", "skills"]
        mask = pd.Series(False, index=table_df.index)
        for col in search_cols:
            if col in table_df.columns:
                mask = mask | table_df[col].astype(str).str.lower().str.contains(
                    needle,
                    na=False,
                    regex=False,
                )
        table_df = table_df[mask]

    if table_df.empty:
        st.info("No rows match the search within the current filters.")
    else:
        display_df = table_df.copy()
        display_df["salary_range"] = display_df.apply(format_salary_range, axis=1)
        if "posted_date" in display_df.columns:
            display_df["posted_date"] = display_df["posted_date"].dt.date.astype("string")

        display_cols = [
            "job_id",
            "title",
            "industry",
            "seniority",
            "city",
            "work_mode",
            "salary_range",
            "salary_is_disclosed",
            "skills",
            "posted_date",
            "source",
            "is_sample_data",
            "confidence_level",
        ]
        display_cols = [col for col in display_cols if col in display_df.columns]
        st.dataframe(
            display_df[display_cols],
            hide_index=True,
            width="stretch",
            column_config={
                "job_id": "Job ID",
                "title": "Title",
                "industry": "Industry",
                "seniority": "Seniority",
                "city": "City",
                "work_mode": "Work mode",
                "salary_range": "Salary range",
                "salary_is_disclosed": "Salary disclosed",
                "skills": "Skills",
                "posted_date": "Posted date",
                "source": "Source",
                "is_sample_data": "Sample data",
                "confidence_level": "Confidence",
            },
        )
        st.caption("The table is sortable in Streamlit. Use search to narrow rows.")
        st.download_button(
            "Download filtered rows CSV",
            data=display_df[display_cols].to_csv(index=False).encode("utf-8"),
            file_name="vn_job_radar_filtered_rows.csv",
            mime="text/csv",
        )
    render_footer()

with tabs[6]:
    st.subheader("Recommendations")
    st.write(
        "This page converts the selected sample into cautious next steps. It does "
        "not claim market truth while the data is synthetic."
    )

    recommendations: list[tuple[str, str]] = []
    if not dynamic_scores.empty:
        top_three = ", ".join(dynamic_scores.head(3)["industry"].astype(str).tolist())
        recommendations.append(
            (
                "Shortlist industries",
                f"Start review with the top relative-score industries in this selection: {top_three}. Validate them with real postings before using externally.",
            )
        )

    if not skills_long.empty:
        top_skills = (
            skills_long.groupby("skill")["job_id"]
            .nunique()
            .sort_values(ascending=False)
            .head(5)
            .index.tolist()
        )
        recommendations.append(
            (
                "Build a skill checklist",
                "Use recurring skills as a first learning checklist: " + ", ".join(top_skills) + ".",
            )
        )

    disclosure_rate = filtered_jobs["salary_is_disclosed"].mean()
    if disclosure_rate < 0.7:
        salary_note = (
            "Salary visibility is limited in this selection, so avoid over-weighting salary comparisons."
        )
    else:
        salary_note = (
            "Salary disclosure is relatively high in this selection, but salary benchmarks still use disclosed postings only."
        )
    recommendations.append(("Use salary carefully", salary_note))

    if is_sample:
        recommendations.append(
            (
                "Move from demo to evidence",
                "Replace sample rows with ToS-compliant real data, then rerun `python -m src.analyze` before publishing insights.",
            )
        )

    cols = st.columns(2)
    for index, (title, body) in enumerate(recommendations):
        cols[index % 2].markdown(
            f"""
            <div class="rec-card">
                <div class="card-title">{html.escape(title)}</div>
                <div class="card-body">{html.escape(body)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### Suggested next steps")
    st.markdown(
        """
        1. Confirm source permissions and update `docs/source_log.md`.
        2. Collect real public postings with provenance.
        3. Rebuild final data with `python -m src.analyze`.
        4. Re-check low-n salary groups and skill extraction quality.
        5. Capture screenshots only with the visible data-status badge.
        """
    )
    render_footer()

with tabs[7]:
    st.subheader("Methodology & Limitations")
    st.write(
        "This page answers: how were the dataset and scores built, and what should users not infer?"
    )

    doc_tabs = st.tabs(["Methodology", "Limitations", "Data Dictionary"])
    with doc_tabs[0]:
        st.markdown(read_doc("methodology.md"))
    with doc_tabs[1]:
        st.markdown(read_doc("limitations.md"))
    with doc_tabs[2]:
        st.markdown(read_doc("data_dictionary.md"))

    source_log = ROOT / "docs" / "source_log.md"
    if source_log.exists():
        with st.expander("Source log"):
            st.markdown(source_log.read_text(encoding="utf-8"))
    render_footer()
