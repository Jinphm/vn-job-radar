# Public Framing — VN Job Radar

Chuẩn wording khi nói về project này ở nơi công khai (GitHub, LinkedIn, CV, portfolio).
Nguyên tắc: **không bao giờ** để người đọc tưởng số liệu hiện tại là thị trường thật.
Dataset hiện tại là **synthetic sample** (`is_sample_data=True`, 600 dòng). Khi có data
thật (ToS-first), cập nhật file này cùng nhãn trong README/dashboard.

---

## 1. GitHub About (1 dòng, ≤350 ký tự)

> Reproducible data pipeline + 8-tab Streamlit dashboard for Vietnam entry-level job signals (demand, salary transparency, skills, industry scores). Currently ships **synthetic sample data** — an engineering demo; ToS-first real collection is the next step. 38 tests passing.

## 2. Đoạn chuẩn cho LinkedIn / CV / portfolio page

> **VN Job Radar** — a reproducible data product exploring entry-level job demand, salary
> transparency, and skills in Vietnam. I built the full pipeline
> (collect → clean → validate → score) with schema + PII validation, a documented 0–100
> industry scoring model, a polished 8-tab Streamlit dashboard, and a 38-test suite.
> The current dataset is **synthetic sample data** used to prove the engineering end-to-end;
> ToS-first collection of real postings is the documented next step. The point of the project
> is data honesty: every number is labelled SAMPLE until real data replaces it.

## 3. LinkedIn post draft

> 🧭 Side project: **VN Job Radar** — giúp SV/fresh grad Việt Nam nhìn thị trường việc làm entry-level bằng dữ liệu thay vì lời đồn.
>
> Bản build đầu tiên là một **engineering demo trung thực**:
> - Pipeline tái lập được: collect → clean → validate → score (schema, enum, PII checks)
> - Mô hình chấm điểm ngành 0–100 công khai công thức (demand / pay / transparency)
> - Dashboard Streamlit 8 tab, filter-aware, có badge trạng thái dữ liệu
> - 38 tests, docs đầy đủ (methodology, limitations, source log)
>
> ⚠️ Điểm quan trọng nhất: **data hiện tại là synthetic sample** — mọi số đều gắn nhãn SAMPLE, không phải số thị trường thật. Bước tiếp theo là thu thập dữ liệu thật theo hướng ToS-first (đọc robots.txt/Terms trước, throttle, không PII).
>
> Repo: <link GitHub>
> Dashboard demo: <link nếu deploy>
>
> Feedback về methodology / scoring welcome 🙏
> #dataengineering #python #streamlit #vietnam #careerdata

## 4. Portfolio bullet points (CV, 2–3 dòng)

- Built **VN Job Radar**, an end-to-end data product (Python/pandas/Streamlit): reproducible collect→clean→validate→score pipeline, documented 0–100 industry scoring model, and an 8-tab filter-aware dashboard; 38 automated tests.
- Engineered data honesty in: per-row provenance (`is_sample_data`, `confidence_level`), PII/enum/schema validation gates, SAMPLE labelling across README/dashboard/reports until ToS-compliant real data lands.
- Wrote full analyst-grade docs: methodology, data dictionary, limitations, source log with per-source robots.txt/ToS verification workflow.

## 5. Những câu KHÔNG được nói (khi data còn sample)

- ❌ "Phân tích 600 tin tuyển dụng tại Việt Nam" → chưa có tin thật nào.
- ❌ "Marketing là ngành đáng vào nhất 2026" → số minh họa từ sample.
- ❌ Bất kỳ trích dẫn median lương / ranking nào không kèm chữ SAMPLE.
- ✅ Thay bằng: "pipeline/dashboard demo trên synthetic sample data".

## 6. Kaggle dataset description

**Status: PENDING REAL DATA.** Không publish dataset sample lên Kaggle như thể là dữ liệu
thị trường. Khi Phase B (real collection) hoàn tất với license rõ ràng, dùng khung sau:

> **VN Entry-Level Job Postings (snapshot YYYY-MM)**
> Public job-posting fields for entry-level roles in Vietnam, collected ToS-first
> (robots.txt + Terms verified per source — see `methodology.md` / `source_log`).
> N postings, M industries, K cities. Salary normalized to million VND/month.
> No applicant PII. Columns documented in `data_dictionary.md`.
> License: <license>. Attribution: <sources>. Collection date(s): <dates>.
