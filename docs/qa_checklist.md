# QA Checklist — VN Job Radar (build status)

Tick khi PASS. Trạng thái sau iteration polish + fix (Level 4 build).

## Data integrity
- [x] Load dataset không lỗi encoding tiếng Việt.
- [x] Schema đủ cột, đúng dtype (`tests/test_data_schema.py`).
- [x] `job_id` unique.
- [x] Không NaN ở cột required.
- [x] `salary_max ≥ salary_min` khi cả hai có giá trị.
- [x] Lương trong `[0,500]` triệu.
- [x] `skills` là JSON list, lowercase.
- [x] Không PII (guard email + phone trong validate).
- [x] Mọi dòng `is_sample_data=True` (bản mẫu).

## Pipeline
- [x] `python -m src.analyze` chạy end-to-end.
- [x] `collect → clean → validate → score → final` tạo đủ file.
- [x] Validation PASS (0 issue).

## Scoring
- [x] Industry score trong `[0,100]` (`tests/test_scoring.py`).
- [x] Rank đơn điệu giảm theo score.
- [x] Mọi ngành được chấm.
- [x] Skill share trong `[0,1]`.

## Dashboard
- [x] `streamlit run dashboard/app.py` phục vụ HTTP 200 (headless smoke).
- [x] Có cảnh báo sample data (badge + banner).
- [x] 8 tab: Overview, Ranking & Scores, Salary, Skills, Trend, Data Explorer, Recommendations, Methodology.
- [x] Sidebar filter filter-aware toàn bộ tab.
- [x] Empty-state 0-row (xác nhận trong `docs/dashboard_qa.md`).
- [x] Responsive/polish (mobile 390px smoke — `docs/dashboard_qa.md`).

## Tests
- [x] 38/38 pytest pass (`python -m pytest -q -p no:cacheprovider`).

## Docs
- [x] methodology / data_dictionary / source_log / assumptions / limitations có.
- [x] Disclaimer + trạng thái sample rõ.

## Legal/ToS
- [x] SOURCE_LOG có checklist robots.txt mỗi nguồn.
- [x] Không code bypass login/captcha.
- [x] `collect_real()` chủ ý NotImplemented đến khi verify ToS.
