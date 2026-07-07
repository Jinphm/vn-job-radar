"""VN Job Radar dashboard.

Giao dien tieng Viet, phong cach "catalog 1996": khung den, the mau phang,
goc vuong, tem sticker. Bar chart nam ngang de ten nhom doc duoc.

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

import altair as alt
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
    "Dữ liệu mẫu tổng hợp, chỉ dùng để demo sản phẩm và pipeline. "
    "Không dùng các con số hiện tại làm bằng chứng thị trường."
)
FOOTER_DISCLAIMER = (
    "Các con số được ước lượng từ dữ liệu tin tuyển dụng và không phải "
    "tư vấn chính thức về nghề nghiệp, lương hay thị trường lao động."
)

# --- Theme detection (light/dark) -------------------------------------------
def _theme_type() -> str:
    try:
        return str(st.context.theme.type or "light")
    except Exception:
        return "light"


IS_DARK = _theme_type() == "dark"

# --- Typography tokens (Vietnamese-friendly stacks) --------------------------
# Copernicus / Tiempos / StyreneB are commercial; web-safe stand-ins with full
# Vietnamese diacritic support are loaded from Google Fonts in inject_css().
FONT_DISPLAY = "Copernicus, 'Tiempos Headline', 'Source Serif 4', Georgia, serif"
FONT_UI = "StyreneB, Inter, 'Segoe UI', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, Consolas, monospace"

# --- Catalog palette, theme-aware tokens (flat fills, sharp corners) ---------
RED = "#e91d2a"          # reserved: SAMPLE warning panel + theme accent only
YELLOW = "#fcc20f"       # sticker yellow (SAMPLE badge)
HERO_BG = "#000000"
HERO_INK = "#f5f1e8"
CARD_BODY_INK = "#141413"  # pastel tint bodies always carry dark ink

if IS_DARK:
    CANVAS = "#211f1c"        # page background
    SURFACE = "#2a2722"       # sidebar / chart panel
    INK = "#ece7dc"           # primary text
    MUTED = "#b3ac9d"         # secondary text
    FRAME = "#ece7dc"         # page frame + hairlines (ivory on dark)
    GRID = "#3d3a30"
    LINK_BLUE = "#9db8ff"
    BTN_BG, BTN_INK = "#ece7dc", "#141413"
    TITLEBAR_BG, TITLEBAR_INK = "#141413", "#ece7dc"
    CHART_BG = "#2a2722"
else:
    CANVAS = "#ffffff"
    SURFACE = "#f5f2e9"
    INK = "#141413"
    MUTED = "#5f594c"
    FRAME = "#000000"
    GRID = "#eceadf"
    LINK_BLUE = "#0000ee"
    BTN_BG, BTN_INK = "#141413", "#ffffff"
    TITLEBAR_BG, TITLEBAR_INK = "#ffffff", "#141413"
    CHART_BG = "#ffffff"

# 8 catalog tints — one per industry, reused across every chart and card.
INDUSTRY_TINTS = {
    "Information Technology": "#8c9ae0",  # periwinkle
    "Marketing": "#d77a7a",               # salmon
    "Sales": "#e6915d",                   # peach
    "Finance & Accounting": "#8e8a25",    # olive
    "Human Resources": "#b3bd95",         # sage
    "Design": "#9ab6c8",                  # sky
    "Customer Service": "#a5b8c0",        # steel
    "Logistics": "#c0d4a7",               # lime
}
FALLBACK_TINT = "#a5b8c0"
CARD_TINTS = list(INDUSTRY_TINTS.values())


def industry_color(name: object) -> str:
    return INDUSTRY_TINTS.get(str(name), FALLBACK_TINT)


def inject_css() -> None:
    from string import Template

    css = Template(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap');

        /* ---- page frame: the literal border around everything ---- */
        .stApp {
            border: 8px solid $FRAME;
            background: $CANVAS;
        }
        .block-container {
            max-width: 1280px;
            padding-top: 2.4rem;
            padding-bottom: 2rem;
        }
        /* ---- type system: serif display, sans UI/body, mono code ---- */
        html, body, .stApp, .stMarkdown p, .stMarkdown li, .stCaption, label, input {
            font-family: $FONT_UI;
        }
        .stApp, .stMarkdown p, .stMarkdown li { color: $INK; }
        .stMarkdown p, .stMarkdown li { font-size: 1rem; line-height: 1.55; }
        code, pre, kbd { font-family: $FONT_MONO; }
        h1, h2, h3 {
            font-family: $FONT_DISPLAY;
            font-weight: 400 !important;
            text-transform: none;
            color: $INK;
        }
        h1 { font-size: 2.25rem; letter-spacing: -0.5px; line-height: 1.15; }
        h2 { font-size: 1.75rem; letter-spacing: -0.3px; line-height: 1.2; }
        h3 { font-size: 1.55rem; letter-spacing: -0.3px; line-height: 1.2; }
        h4, h5, h6 {
            font-family: $FONT_UI;
            font-weight: 500 !important;
            font-size: 1.1rem;
            color: $INK;
        }
        a, a:visited { color: $LINK_BLUE !important; text-decoration: underline; }
        /* ---- hero: black top banner (both modes) ---- */
        .hero {
            background: $HERO_BG;
            border: 1px solid $FRAME;
            border-radius: 0;
            padding: 1.15rem 1.4rem 1.05rem;
            margin-bottom: 0.9rem;
            position: relative;
        }
        .eyebrow {
            color: #fcc20f;
            font-family: $FONT_UI;
            font-size: 0.72rem;
            font-weight: 500;
            letter-spacing: 1.5px;
            text-transform: uppercase;
            margin-bottom: 0.25rem;
        }
        .hero h1 {
            color: $HERO_INK !important;
            font-family: $FONT_DISPLAY;
            font-size: 2.9rem;
            font-weight: 400;
            letter-spacing: -1px;
            line-height: 1.05;
            margin: 0 0 0.45rem;
            text-transform: none;
        }
        .hero p {
            color: #d9d4c7;
            font-family: $FONT_UI;
            font-size: 1.0rem;
            line-height: 1.55;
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
            border-radius: 0;
            display: inline-block;
            font-family: $FONT_UI;
            font-size: 0.76rem;
            font-weight: 500;
            padding: 0.26rem 0.6rem;
        }
        .badge {
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 1.5px;
            text-transform: uppercase;
        }
        .badge.sample {
            background: #fcc20f;
            border: 1px solid #000000;
            box-shadow: 2px 2px 0 #ffffff;
            color: #000000;
            transform: rotate(-2deg);
        }
        .badge.real {
            background: #c0d4a7;
            border: 1px solid #000000;
            color: #000000;
        }
        .badge.mixed {
            background: #e6915d;
            border: 1px solid #000000;
            color: #000000;
        }
        .pill {
            background: #ffffff;
            border: 1px solid #000000;
            color: #000000;
        }
        /* ---- red CTA panel: one per page, reserved for the SAMPLE warning ---- */
        .cta-red {
            background: #e91d2a;
            border: 1px solid $FRAME;
            border-radius: 0;
            color: #fff8e1;
            font-family: $FONT_UI;
            font-size: 1.0rem;
            line-height: 1.55;
            margin: 0 0 1rem;
            padding: 0.85rem 1rem;
        }
        .cta-red strong { color: #ffffff; }
        .cta-red code { background: #ffffff; color: #141413; padding: 0 0.3rem; }
        /* ---- ribbon cards: title bar + pastel tinted body, 1px ink border ---- */
        .metric-card, .insight-card, .rec-card {
            background: $TITLEBAR_BG;
            border: 1px solid $FRAME;
            border-radius: 0;
            box-shadow: none;
            height: 100%;
            padding: 0;
        }
        .metric-label, .card-title {
            background: $TITLEBAR_BG;
            border-bottom: 1px solid $FRAME;
            color: $TITLEBAR_INK;
            font-family: $FONT_UI;
            font-size: 0.72rem;
            font-weight: 500;
            letter-spacing: 1.5px;
            margin: 0;
            padding: 0.42rem 0.7rem;
            text-transform: uppercase;
        }
        .metric-value {
            color: $CARD_BODY_INK;
            font-family: $FONT_DISPLAY;
            font-size: 1.75rem;
            font-weight: 400;
            letter-spacing: -0.3px;
            line-height: 1.15;
            padding: 0.5rem 0.7rem 0.1rem;
        }
        .metric-help, .card-body {
            color: $CARD_BODY_INK;
            font-family: $FONT_UI;
            font-size: 0.85rem;
            line-height: 1.45;
            padding: 0.15rem 0.7rem 0.6rem;
        }
        .card-body { padding-top: 0.5rem; }
        /* pastel tint bodies — always dark ink inside (both modes) */
        .tint-0 .metric-value, .tint-0 .metric-help, .tint-0 .card-body { background: #dfe3f5; }
        .tint-1 .metric-value, .tint-1 .metric-help, .tint-1 .card-body { background: #f0d3d3; }
        .tint-2 .metric-value, .tint-2 .metric-help, .tint-2 .card-body { background: #f5ddca; }
        .tint-3 .metric-value, .tint-3 .metric-help, .tint-3 .card-body { background: #e3e2c4; }
        .tint-4 .metric-value, .tint-4 .metric-help, .tint-4 .card-body { background: #e2e7d3; }
        .tint-5 .metric-value, .tint-5 .metric-help, .tint-5 .card-body { background: #dbe6ec; }
        .tint-6 .metric-value, .tint-6 .metric-help, .tint-6 .card-body { background: #e0e8ea; }
        .tint-7 .metric-value, .tint-7 .metric-help, .tint-7 .card-body { background: #e4eeda; }
        .summary-callout {
            background: #e2e7d3;
            border: 1px solid $FRAME;
            border-radius: 0;
            color: #141413;
            font-family: $FONT_UI;
            line-height: 1.55;
            margin: 0.75rem 0 1.1rem;
            padding: 0.9rem 1rem;
        }
        .small-note {
            color: $MUTED;
            font-size: 0.84rem;
            line-height: 1.45;
        }
        /* ---- tabs: medium-weight sans labels ---- */
        div[data-testid="stTabs"] button p {
            font-family: $FONT_UI;
            font-weight: 500;
            text-transform: none;
            font-size: 0.88rem;
        }
        /* ---- sidebar: paper panel with ink divider ---- */
        section[data-testid="stSidebar"] {
            background: $SURFACE;
            border-right: 2px solid $FRAME;
        }
        section[data-testid="stSidebar"] h2 {
            font-size: 1.35rem;
        }
        section[data-testid="stSidebar"] .small-note { color: $MUTED; }
        /* ---- flatten widget chrome: sharp corners everywhere ---- */
        .stDownloadButton button, .stButton button {
            background: $BTN_BG !important;
            border: 1px solid $FRAME !important;
            border-radius: 0 !important;
            color: $BTN_INK !important;
            font-family: $FONT_UI !important;
            font-weight: 500 !important;
            text-transform: none;
        }
        div[data-testid="stAlert"] {
            border: 1px solid $FRAME;
            border-radius: 0;
        }
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div,
        .stTextInput input,
        .stDateInput input {
            border-radius: 0 !important;
        }
        div[data-testid="stExpander"] {
            border: 1px solid $FRAME;
            border-radius: 0;
        }
        </style>
        """
    ).substitute(
        FRAME=FRAME,
        CANVAS=CANVAS,
        SURFACE=SURFACE,
        INK=INK,
        MUTED=MUTED,
        LINK_BLUE=LINK_BLUE,
        HERO_BG=HERO_BG,
        HERO_INK=HERO_INK,
        BTN_BG=BTN_BG,
        BTN_INK=BTN_INK,
        TITLEBAR_BG=TITLEBAR_BG,
        TITLEBAR_INK=TITLEBAR_INK,
        CARD_BODY_INK=CARD_BODY_INK,
        FONT_DISPLAY=FONT_DISPLAY,
        FONT_UI=FONT_UI,
        FONT_MONO=FONT_MONO,
    )
    st.markdown(css, unsafe_allow_html=True)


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
    return f"{float(value):,.1f} tr VND/tháng"


def format_salary_range(row: pd.Series) -> str:
    if not bool(row.get("salary_is_disclosed", False)):
        return "Không công khai"
    lo = row.get("salary_min")
    hi = row.get("salary_max")
    if pd.isna(lo) and pd.isna(hi):
        return "Không công khai"
    if pd.isna(lo):
        return f"Đến {float(hi):.1f} tr"
    if pd.isna(hi):
        return f"Từ {float(lo):.1f} tr"
    return f"{float(lo):.1f}–{float(hi):.1f} tr"


def date_span(df: pd.DataFrame) -> str:
    if "posted_date" not in df.columns:
        return "N/A"
    dates = df["posted_date"].dropna()
    if dates.empty:
        return "N/A"
    return f"{dates.min().date()} đến {dates.max().date()}"


def compact_date_span(df: pd.DataFrame) -> str:
    if "posted_date" not in df.columns:
        return "N/A"
    dates = df["posted_date"].dropna()
    if dates.empty:
        return "N/A"
    start = dates.min()
    end = dates.max()
    if start.year == end.year:
        return f"Th{start.month} – Th{end.month}/{end.year}"
    return f"Th{start.month}/{start.year} – Th{end.month}/{end.year}"


def last_updated(jobs: pd.DataFrame) -> str:
    if "scraped_at_dt" in jobs.columns:
        scraped = jobs["scraped_at_dt"].dropna()
        if not scraped.empty:
            return str(scraped.max().date())
    if "posted_date" in jobs.columns:
        posted = jobs["posted_date"].dropna()
        if not posted.empty:
            return str(posted.max().date())
    return "Không rõ"


def read_doc(name: str) -> str:
    path = ROOT / "docs" / name
    if not path.exists():
        return f"Thiếu file `docs/{name}`."
    return path.read_text(encoding="utf-8")


def render_header(jobs: pd.DataFrame) -> None:
    status_text, status_class, status_short = get_data_status(jobs)
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">Thị trường lao động entry-level Việt Nam</div>
            <h1>VN Job Radar</h1>
            <p>
                Bảng điều khiển giúp khám phá nhu cầu tuyển dụng, mức độ minh bạch
                lương, kỹ năng và điểm cơ hội theo ngành — từ một bộ dữ liệu tin
                tuyển dụng tái lập được.
            </p>
            <div class="badge-row">
                <span class="badge {status_class}">{html.escape(status_short)}</span>
                <span class="pill">Cập nhật: {html.escape(last_updated(jobs))}</span>
                <span class="pill">Số dòng: {format_int(len(jobs))}</span>
                <span class="pill">Khoảng ngày đăng: {html.escape(date_span(jobs))}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if status_text == "Sample data":
        st.markdown(
            """
            <div class="cta-red">
                <strong>Trạng thái dữ liệu: SAMPLE (dữ liệu mẫu).</strong>
                Toàn bộ các dòng hiện tại là bản ghi tổng hợp từ <code>sample_generator</code>,
                chỉ dùng để demo dashboard và pipeline. Đừng hiểu các con số hiện tại
                là kết quả thị trường thật.
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif status_text == "Mixed data":
        st.warning(
            "Trạng thái dữ liệu: MIXED. Một phần các dòng được đánh dấu là dữ liệu "
            "mẫu. Chỉ diễn giải số liệu sau khi kiểm tra nguồn gốc từng dòng."
        )


def render_metric_cards(metrics: Iterable[tuple[str, str, str]]) -> None:
    metric_list = list(metrics)
    for start in range(0, len(metric_list), 3):
        cols = st.columns(min(3, len(metric_list) - start))
        for offset, (col, (label, value, note)) in enumerate(
            zip(cols, metric_list[start : start + 3])
        ):
            tint = (start + offset) % 8
            col.markdown(
                f"""
                <div class="metric-card tint-{tint}">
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
    for index, (col, (title, body)) in enumerate(zip(cols, cards)):
        col.markdown(
            f"""
            <div class="insight-card tint-{(index + 3) % 8}">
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


def render_hbar_chart(
    series: pd.Series,
    title: str,
    caption: str,
    color_by_industry: bool = False,
    single_color: str = "#9ab6c8",
    value_format: str = ",.0f",
) -> None:
    """Horizontal flat-color bar chart — category names stay horizontal."""
    st.markdown(f"**{title}**")
    chart_data = series.dropna()
    if chart_data.empty:
        st.info("Không đủ dữ liệu cho biểu đồ này sau khi lọc.")
        return

    df = chart_data.reset_index()
    df.columns = ["label", "value"]
    df["label"] = df["label"].astype(str)
    if color_by_industry:
        df["fill"] = df["label"].map(industry_color)
    else:
        df["fill"] = single_color

    height = int(len(df) * 30 + 46)
    chart = (
        alt.Chart(df)
        .mark_bar(stroke=INK, strokeWidth=0.8)
        .encode(
            x=alt.X(
                "value:Q",
                title=None,
                axis=alt.Axis(labelColor=INK, gridColor=GRID, format=value_format),
            ),
            y=alt.Y(
                "label:N",
                sort="-x",
                title=None,
                axis=alt.Axis(labelColor=INK, labelLimit=240, labelFontSize=12),
            ),
            color=alt.Color("fill:N", scale=None, legend=None),
            tooltip=[
                alt.Tooltip("label:N", title="Nhóm"),
                alt.Tooltip("value:Q", title="Giá trị", format=value_format),
            ],
        )
        .properties(height=height, background=CHART_BG)
        .configure_view(stroke=FRAME, strokeWidth=1)
        .configure_axis(labelFont="Inter", titleFont="Inter", titleColor=INK)
    )
    st.altair_chart(chart, use_container_width=True, theme=None)
    st.caption(caption)


def render_grouped_hbar_chart(
    frame: pd.DataFrame,
    group_col: str,
    value_cols: dict[str, str],
    colors: list[str],
    title: str,
    caption: str,
    x_title: str | None = None,
) -> None:
    """Grouped horizontal bars (e.g. salary min/mid/max per industry)."""
    st.markdown(f"**{title}**")
    data = frame.dropna(how="all", subset=list(value_cols))
    if data.empty:
        st.info("Không đủ dữ liệu cho biểu đồ này sau khi lọc.")
        return

    long = data.melt(
        id_vars=group_col,
        value_vars=list(value_cols),
        var_name="metric",
        value_name="value",
    )
    long["metric"] = long["metric"].map(value_cols)

    height = int(data[group_col].nunique() * (len(value_cols) * 15 + 14) + 60)
    chart = (
        alt.Chart(long)
        .mark_bar(stroke=INK, strokeWidth=0.8)
        .encode(
            y=alt.Y(
                f"{group_col}:N",
                sort=alt.EncodingSortField(field="value", op="max", order="descending"),
                title=None,
                axis=alt.Axis(labelColor=INK, labelLimit=240, labelFontSize=12),
            ),
            yOffset=alt.YOffset("metric:N", sort=list(value_cols.values())),
            x=alt.X(
                "value:Q",
                title=x_title,
                axis=alt.Axis(labelColor=INK, gridColor=GRID),
            ),
            color=alt.Color(
                "metric:N",
                scale=alt.Scale(domain=list(value_cols.values()), range=colors),
                legend=alt.Legend(title=None, orient="top", labelFont="Inter", labelColor=INK),
            ),
            tooltip=[
                alt.Tooltip(f"{group_col}:N", title="Nhóm"),
                alt.Tooltip("metric:N", title="Chỉ số"),
                alt.Tooltip("value:Q", title="Giá trị", format=",.1f"),
            ],
        )
        .properties(height=height, background=CHART_BG)
        .configure_view(stroke=FRAME, strokeWidth=1)
        .configure_axis(labelFont="Inter", titleFont="Inter", titleColor=INK)
    )
    st.altair_chart(chart, use_container_width=True, theme=None)
    st.caption(caption)


def render_line_chart(
    series_or_frame: pd.Series | pd.DataFrame,
    title: str,
    caption: str,
    colors: list[str] | str = INK,
) -> None:
    st.markdown(f"**{title}**")
    if isinstance(series_or_frame, pd.DataFrame):
        chart_data = series_or_frame.dropna(how="all")
    else:
        chart_data = series_or_frame.dropna()
    if chart_data.empty:
        st.info("Không đủ dữ liệu ngày tháng cho biểu đồ này sau khi lọc.")
        return
    st.line_chart(chart_data, height=300, width="stretch", color=colors)
    st.caption(caption)


def filter_jobs(jobs: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    industries = sorted_options(jobs["industry"])
    cities = sorted_options(jobs["city"])
    seniorities = sorted_options(jobs["seniority"])
    work_modes = sorted_options(jobs["work_mode"])

    default_seniority = [s for s in ["entry", "intern"] if s in seniorities] or seniorities

    with st.sidebar:
        st.header("Bộ lọc")
        st.caption("Bỏ trống một bộ lọc để bao gồm tất cả giá trị.")
        selected_industries = st.multiselect(
            "Ngành", industries, default=[], placeholder="Tất cả ngành"
        )
        selected_cities = st.multiselect(
            "Thành phố", cities, default=[], placeholder="Tất cả thành phố"
        )
        selected_seniority = st.multiselect(
            "Cấp bậc",
            seniorities,
            default=default_seniority,
            placeholder="Tất cả cấp bậc",
        )
        selected_work_modes = st.multiselect(
            "Hình thức làm việc", work_modes, default=[], placeholder="Tất cả hình thức"
        )

        date_value: tuple[date, date] | date | tuple[()] | None = None
        if "posted_date" in jobs.columns and jobs["posted_date"].notna().any():
            posted = jobs["posted_date"].dropna()
            date_value = st.date_input(
                "Khoảng ngày đăng tin",
                value=(posted.min().date(), posted.max().date()),
                min_value=posted.min().date(),
                max_value=posted.max().date(),
            )

        only_disclosed = st.checkbox("Chỉ tin công khai lương", value=False)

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
        st.subheader("Bối cảnh dữ liệu")
        st.markdown(f"**Trạng thái:** {status_short}")
        st.markdown(f"**Số dòng sau lọc:** {format_int(len(filtered))} / {format_int(len(jobs))}")
        st.markdown(f"**Nguồn:** `{sources}`")
        st.markdown(f"**Cập nhật:** {last_updated(jobs)}")
        st.markdown(
            '<p class="small-note">Công thức điểm: 0,50 nhu cầu + 0,35 lương + '
            "0,15 minh bạch lương. Điểm là so sánh tương đối trong dữ liệu đang chọn.</p>",
            unsafe_allow_html=True,
        )
        if status_text != "Real data":
            st.warning(DISCLAIMER)
        else:
            st.info(FOOTER_DISCLAIMER)


def overview_metrics(filtered: pd.DataFrame) -> list[tuple[str, str, str]]:
    disclosed = filtered[filtered["salary_is_disclosed"]]
    median_salary = disclosed["salary_mid"].median() if not disclosed.empty else pd.NA
    median_value = "N/A" if pd.isna(median_salary) else f"{float(median_salary):.1f} tr"
    return [
        ("Tin sau lọc", format_int(len(filtered)), "Số dòng sau bộ lọc sidebar"),
        ("Số ngành", format_int(filtered["industry"].nunique()), "Ngành nghề khác nhau"),
        ("Số thành phố", format_int(filtered["city"].nunique()), "Địa điểm khác nhau"),
        (
            "Công khai lương",
            format_pct(filtered["salary_is_disclosed"].mean() if len(filtered) else None),
            "Tỷ lệ tin có ghi khoảng lương",
        ),
        ("Lương trung vị", median_value, "Triệu VND/tháng, chỉ tin công khai"),
        ("Khoảng ngày đăng", compact_date_span(filtered), date_span(filtered)),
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
                "Nhóm lớn nhất",
                f"{top_industry} có {industry_counts.iloc[0]:,} tin ({share:.0%}) trong dữ liệu đang chọn.",
            )
        )

    if not score_df.empty:
        top_score = score_df.iloc[0]
        cards.append(
            (
                "Điểm tương đối cao nhất",
                f"{top_score['industry']} xếp thứ nhất với {top_score['score']:.1f}/100 điểm theo công thức công khai.",
            )
        )

    if not skills_long.empty:
        skill_counts = skills_long.groupby("skill")["job_id"].nunique().sort_values(ascending=False)
        top_skill = str(skill_counts.index[0])
        cards.append(
            (
                "Kỹ năng phổ biến nhất",
                f"{top_skill} xuất hiện trong {skill_counts.iloc[0]:,} tin đang chọn.",
            )
        )

    disclosure_rate = filtered["salary_is_disclosed"].mean() if len(filtered) else pd.NA
    if pd.notna(disclosure_rate):
        cards.append(
            (
                "Minh bạch lương",
                f"{disclosure_rate:.0%} tin đang chọn có công khai khoảng lương.",
            )
        )

    if sample:
        cards.append(
            (
                "Rào chắn diễn giải",
                "Toàn bộ dòng hiện tại là dữ liệu tổng hợp — chỉ xem các thẻ này như tín hiệu demo sản phẩm.",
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
        "Không tìm thấy bộ dữ liệu final. Chạy `python -m src.analyze` trước để tạo "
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
    st.info("Không có dòng nào khớp bộ lọc hiện tại. Nới rộng bộ lọc ở sidebar để tiếp tục.")
    render_footer()
    st.stop()

dynamic_scores = compute_industry_scores(filtered_jobs)
skills_long = build_skills_long(filtered_jobs)
is_sample = get_data_status(jobs)[2] != "REAL"

st.subheader("Tổng quan điều hành")
render_metric_cards(overview_metrics(filtered_jobs))
st.markdown("#### Tín hiệu nổi bật")
render_cards(insight_cards(filtered_jobs, dynamic_scores, skills_long, is_sample))
st.markdown(
    """
    <div class="summary-callout">
        <strong>Tóm tắt khuyến nghị:</strong>
        dùng dashboard này để khoanh vùng ngành, so sánh mức minh bạch lương và
        nhận diện kỹ năng lặp lại. Vì dữ liệu hiện tại là dữ liệu mẫu, hãy kiểm
        chứng mọi pattern bằng tin tuyển dụng thật trước khi ra quyết định.
    </div>
    """,
    unsafe_allow_html=True,
)

tabs = st.tabs(
    [
        "Tổng quan",
        "Xếp hạng & Điểm",
        "Chuẩn lương",
        "Nhu cầu kỹ năng",
        "Xu hướng",
        "Khám phá dữ liệu",
        "Khuyến nghị",
        "Phương pháp & Giới hạn",
    ]
)

with tabs[0]:
    st.subheader("Tổng quan")
    st.write(
        "Trang này trả lời: dữ liệu đang chọn có nhiều tin nhất ở đâu, và mẫu "
        "phân bố thế nào theo thành phố và hình thức làm việc?"
    )
    col1, col2 = st.columns(2)
    with col1:
        render_hbar_chart(
            filtered_jobs["industry"].value_counts().head(15),
            "Số tin theo ngành",
            "Số đếm dựa trên bộ lọc sidebar hiện tại.",
            color_by_industry=True,
        )
    with col2:
        render_hbar_chart(
            filtered_jobs["city"].value_counts().head(10),
            "Số tin theo thành phố",
            "Dùng để nhận ra mức tập trung địa điểm trong mẫu đang chọn.",
            single_color="#a5b8c0",
        )

    col3, col4 = st.columns(2)
    with col3:
        render_hbar_chart(
            filtered_jobs["work_mode"].value_counts(),
            "Số tin theo hình thức làm việc",
            "Hình thức làm việc được chuẩn hóa thành onsite, hybrid, remote hoặc unknown.",
            single_color="#8e8a25",
        )
    with col4:
        render_hbar_chart(
            filtered_jobs["seniority"].value_counts(),
            "Số tin theo cấp bậc",
            "Dữ liệu mẫu hiện tại tập trung vào vị trí intern và entry-level.",
            single_color="#e6915d",
        )
    render_footer()

with tabs[1]:
    st.subheader("Xếp hạng & Điểm")
    st.write(
        "Trang này trả lời: ngành nào xếp cao hơn sau khi kết hợp nhu cầu, "
        "lương trung vị và mức minh bạch lương?"
    )
    st.info(
        "Công thức điểm: 0,50 nhu cầu + 0,35 lương + 0,15 minh bạch lương. "
        "Điểm là so sánh tương đối trong dữ liệu đang chọn, không phải đo lường thị trường tuyệt đối."
    )

    if dynamic_scores.empty:
        st.info("Không đủ dữ liệu để tính điểm ngành sau khi lọc.")
    else:
        score_chart = dynamic_scores.set_index("industry")["score"].sort_values(ascending=False)
        render_hbar_chart(
            score_chart,
            "Điểm cơ hội tương đối theo ngành",
            "Điểm cao hơn = nhiều tin hơn, lương trung vị công khai cao hơn và minh bạch lương tốt hơn.",
            color_by_industry=True,
            value_format=",.1f",
        )
        score_table = dynamic_scores.copy()
        score_table["disclosure_rate"] = score_table["disclosure_rate"] * 100
        st.dataframe(
            score_table,
            hide_index=True,
            width="stretch",
            column_config={
                "rank": st.column_config.NumberColumn("Hạng", format="%d"),
                "industry": "Ngành",
                "n_postings": st.column_config.NumberColumn("Số tin", format="%d"),
                "median_salary": st.column_config.NumberColumn("Lương trung vị", format="%.1f tr"),
                "disclosure_rate": st.column_config.ProgressColumn(
                    "Công khai lương",
                    format="%.0f%%",
                    min_value=0,
                    max_value=100,
                ),
                "demand_score": st.column_config.NumberColumn("Điểm nhu cầu", format="%.1f"),
                "pay_score": st.column_config.NumberColumn("Điểm lương", format="%.1f"),
                "transparency_score": st.column_config.NumberColumn("Điểm minh bạch", format="%.1f"),
                "score": st.column_config.NumberColumn("Tổng điểm", format="%.1f"),
            },
        )

    if industry_scores is not None:
        with st.expander("File điểm gốc từ pipeline (đối chiếu)"):
            st.caption(
                "`data/final/industry_scores.csv` hiển thị bên dưới để kiểm chứng. "
                "Biểu đồ phía trên tính lại điểm theo bộ lọc hiện tại."
            )
            st.dataframe(industry_scores, hide_index=True, width="stretch")
    render_footer()

with tabs[2]:
    st.subheader("Chuẩn lương")
    st.write(
        "Trang này trả lời: trong các tin có công khai lương, khoảng lương theo "
        "ngành trông thế nào?"
    )
    disclosed_jobs = filtered_jobs[
        filtered_jobs["salary_is_disclosed"] & filtered_jobs["salary_mid"].notna()
    ].copy()

    if disclosed_jobs.empty:
        st.info("Không có tin công khai lương nào khớp bộ lọc hiện tại.")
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
                "Mẫu lương nhỏ cho: "
                + ", ".join(low_n)
                + ". Nhóm có dưới 20 tin công khai lương chỉ nên xem như tín hiệu tham khảo."
            )

        render_grouped_hbar_chart(
            salary_summary,
            group_col="industry",
            value_cols={
                "median_min": "Lương min (trung vị)",
                "median_mid": "Điểm giữa (trung vị)",
                "median_max": "Lương max (trung vị)",
            },
            colors=["#c0d4a7", "#e6915d", "#8c9ae0"],
            title="Khoảng lương trung vị theo ngành",
            caption="Đơn vị: triệu VND/tháng, chỉ dùng tin có công khai lương.",
            x_title="triệu VND/tháng",
        )

        salary_table = salary_summary.copy()
        salary_table["disclosure_rate"] = salary_table["disclosure_rate"] * 100
        st.dataframe(
            salary_table,
            hide_index=True,
            width="stretch",
            column_config={
                "industry": "Ngành",
                "n_disclosed": st.column_config.NumberColumn("Số tin công khai", format="%d"),
                "median_min": st.column_config.NumberColumn("Min trung vị", format="%.1f tr"),
                "median_max": st.column_config.NumberColumn("Max trung vị", format="%.1f tr"),
                "median_mid": st.column_config.NumberColumn("Điểm giữa trung vị", format="%.1f tr"),
                "disclosure_rate": st.column_config.ProgressColumn(
                    "Tỷ lệ công khai",
                    format="%.0f%%",
                    min_value=0,
                    max_value=100,
                ),
            },
        )
    render_footer()

with tabs[3]:
    st.subheader("Nhu cầu kỹ năng")
    st.write(
        "Trang này trả lời: kỹ năng nào xuất hiện nhiều nhất trong các tin đang "
        "chọn — tổng thể và trong một ngành cụ thể?"
    )

    if skills_long.empty:
        st.info("Không có dữ liệu kỹ năng sau khi lọc.")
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
            render_hbar_chart(
                skill_counts.head(20),
                "Kỹ năng hàng đầu trong dữ liệu đang chọn",
                "Số đếm là số tin có nhắc tới từng kỹ năng đã chuẩn hóa.",
                single_color="#9ab6c8",
            )
        with col2:
            industry_options = sorted_options(filtered_jobs["industry"])
            default_industry = (
                filtered_jobs["industry"].value_counts().index[0]
                if len(filtered_jobs)
                else industry_options[0]
            )
            selected_skill_industry = st.selectbox(
                "Ngành muốn xem",
                industry_options,
                index=industry_options.index(default_industry),
            )
            industry_skill_counts = (
                skills_long[skills_long["industry"] == selected_skill_industry]
                .groupby("skill")["job_id"]
                .nunique()
                .sort_values(ascending=False)
            )
            render_hbar_chart(
                industry_skill_counts.head(12),
                f"Kỹ năng hàng đầu: {selected_skill_industry}",
                "Dùng như danh sách học tham khảo từ mẫu, không phải giáo trình chuẩn.",
                single_color=industry_color(selected_skill_industry),
            )

        st.markdown("**Tần suất ngành × kỹ năng**")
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
            heatmap_share.style.background_gradient(cmap="YlGn", axis=None).format("{:.0%}"),
            width="stretch",
        )
        st.caption("Mỗi ô là tỷ lệ tin trong ngành đó có nhắc tới kỹ năng tương ứng.")

        csv = skill_summary.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Tải CSV tóm tắt kỹ năng (đã lọc)",
            data=csv,
            file_name="vn_job_radar_skill_summary_filtered.csv",
            mime="text/csv",
        )

        if skill_demand is not None:
            with st.expander("File nhu cầu kỹ năng gốc từ pipeline (đối chiếu)"):
                st.caption("Kết quả gốc từ `data/final/skill_demand.csv`.")
                st.dataframe(skill_demand, hide_index=True, width="stretch")
    render_footer()

with tabs[4]:
    st.subheader("Xu hướng")
    st.write(
        "Trang này trả lời: ngày đăng tin phân bố thế nào trong dữ liệu đang chọn? "
        "Vì bộ dữ liệu hiện tại chỉ có một kỳ thu thập, đây chưa phải kết luận xu hướng thật."
    )

    unique_snapshots = (
        filtered_jobs["scraped_at_dt"].dropna().dt.date.nunique()
        if "scraped_at_dt" in filtered_jobs.columns
        else 0
    )
    if unique_snapshots < 2:
        st.info(
            "Hiện chỉ có một kỳ thu thập dữ liệu. Hãy xem đây là phân bố ngày đăng "
            "mang tính minh họa; phân tích xu hướng thật cần từ hai kỳ thu thập trở lên."
        )

    dated = filtered_jobs.dropna(subset=["posted_date"]).copy()
    if dated.empty:
        st.info("Không có ngày đăng hợp lệ sau khi lọc.")
    else:
        dated["posted_month"] = dated["posted_date"].dt.to_period("M").dt.to_timestamp()
        monthly = dated.groupby("posted_month")["job_id"].count().rename("số tin")
        render_line_chart(
            monthly,
            "Số tin đăng theo tháng",
            "Số đếm dùng `posted_date` từ các dòng đang chọn.",
            colors="#000000",
        )

        industries_for_compare = dated["industry"].value_counts().index.tolist()
        default_compare = industries_for_compare[:2]
        selected_compare = st.multiselect(
            "So sánh ngành theo tháng",
            industries_for_compare,
            default=default_compare,
        )
        if len(selected_compare) > 2:
            st.warning("Chỉ hiển thị hai ngành đầu tiên được chọn để giữ biểu đồ dễ đọc.")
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
            compare_colors = [industry_color(col) for col in compare_pivot.columns]
            render_line_chart(
                compare_pivot,
                "So sánh theo tháng",
                "So sánh song song chỉ có ý nghĩa sau khi thu thập dữ liệu thật nhiều kỳ.",
                colors=compare_colors,
            )
    render_footer()

with tabs[5]:
    st.subheader("Khám phá dữ liệu")
    st.write(
        "Trang này trả lời: những dòng nào đứng sau các con số, và có kiểm tra nhanh được không?"
    )

    search = st.text_input(
        "Tìm theo chức danh, ngành, thành phố, hình thức, cấp bậc hoặc kỹ năng",
        value="",
        placeholder="Thử: python, marketing, remote, Hà Nội",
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
        st.info("Không có dòng nào khớp từ khóa trong phạm vi bộ lọc hiện tại.")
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
                "job_id": "Mã tin",
                "title": "Chức danh",
                "industry": "Ngành",
                "seniority": "Cấp bậc",
                "city": "Thành phố",
                "work_mode": "Hình thức",
                "salary_range": "Khoảng lương",
                "salary_is_disclosed": "Công khai lương",
                "skills": "Kỹ năng",
                "posted_date": "Ngày đăng",
                "source": "Nguồn",
                "is_sample_data": "Dữ liệu mẫu",
                "confidence_level": "Độ tin cậy",
            },
        )
        st.caption("Bảng sắp xếp được trực tiếp trong Streamlit. Dùng ô tìm kiếm để thu hẹp.")
        st.download_button(
            "Tải CSV các dòng đã lọc",
            data=display_df[display_cols].to_csv(index=False).encode("utf-8"),
            file_name="vn_job_radar_filtered_rows.csv",
            mime="text/csv",
        )
    render_footer()

with tabs[6]:
    st.subheader("Khuyến nghị")
    st.write(
        "Trang này chuyển mẫu dữ liệu đang chọn thành các bước tiếp theo thận trọng. "
        "Không tuyên bố sự thật thị trường khi dữ liệu còn là bản tổng hợp."
    )

    recommendations: list[tuple[str, str]] = []
    if not dynamic_scores.empty:
        top_three = ", ".join(dynamic_scores.head(3)["industry"].astype(str).tolist())
        recommendations.append(
            (
                "Khoanh vùng ngành",
                f"Bắt đầu tìm hiểu từ các ngành điểm tương đối cao nhất trong lựa chọn này: {top_three}. Kiểm chứng bằng tin thật trước khi dùng ra bên ngoài.",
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
                "Lập checklist kỹ năng",
                "Dùng các kỹ năng lặp lại làm checklist học đầu tiên: " + ", ".join(top_skills) + ".",
            )
        )

    disclosure_rate = filtered_jobs["salary_is_disclosed"].mean()
    if disclosure_rate < 0.7:
        salary_note = (
            "Mức hiển thị lương trong lựa chọn này còn hạn chế, nên tránh đặt quá nhiều trọng số vào so sánh lương."
        )
    else:
        salary_note = (
            "Tỷ lệ công khai lương trong lựa chọn này tương đối cao, nhưng chuẩn lương vẫn chỉ dùng tin có công khai."
        )
    recommendations.append(("Dùng dữ liệu lương thận trọng", salary_note))

    if is_sample:
        recommendations.append(
            (
                "Từ demo đến bằng chứng",
                "Thay các dòng mẫu bằng dữ liệu thật tuân thủ ToS, rồi chạy lại `python -m src.analyze` trước khi công bố insight.",
            )
        )

    cols = st.columns(2)
    for index, (title, body) in enumerate(recommendations):
        cols[index % 2].markdown(
            f"""
            <div class="rec-card tint-{(index + 1) % 8}">
                <div class="card-title">{html.escape(title)}</div>
                <div class="card-body">{html.escape(body)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### Các bước tiếp theo gợi ý")
    st.markdown(
        """
        1. Xác nhận quyền thu thập từng nguồn và cập nhật `docs/source_log.md`.
        2. Thu thập tin tuyển dụng công khai thật, kèm nguồn gốc từng dòng.
        3. Dựng lại dữ liệu final bằng `python -m src.analyze`.
        4. Kiểm tra lại các nhóm lương mẫu nhỏ và chất lượng trích xuất kỹ năng.
        5. Chỉ chụp screenshot khi badge trạng thái dữ liệu hiển thị rõ.
        """
    )
    render_footer()

with tabs[7]:
    st.subheader("Phương pháp & Giới hạn")
    st.write(
        "Trang này trả lời: bộ dữ liệu và điểm số được xây thế nào, và người dùng không nên suy diễn gì?"
    )

    doc_tabs = st.tabs(["Phương pháp", "Giới hạn", "Từ điển dữ liệu"])
    with doc_tabs[0]:
        st.markdown(read_doc("methodology.md"))
    with doc_tabs[1]:
        st.markdown(read_doc("limitations.md"))
    with doc_tabs[2]:
        st.markdown(read_doc("data_dictionary.md"))

    source_log = ROOT / "docs" / "source_log.md"
    if source_log.exists():
        with st.expander("Nhật ký nguồn dữ liệu"):
            st.markdown(source_log.read_text(encoding="utf-8"))
    render_footer()
