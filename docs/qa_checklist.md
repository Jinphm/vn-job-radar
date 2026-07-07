# QA Checklist — VN Job Radar (build status)

Tick khi PASS. Trạng thái ở lần build core này.

## Data integrity
- [x] Load dataset không lỗi encoding tiếng Việt.
- [x] Schema đủ cột, đúng dtype (`tests/test_data_schema.py`).
- [x] `job_id` unique.
- [x] Không NaN ở cột required.
- [x] `salary_max ≥ salary_min` khi cả hai có giá trị.
- [x] Lương trong `[0,500]` triệu.
- [x] `skills` là JSON list, lowercase.
- [x] Không PII (guard email trong validate).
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
- [x] Có cảnh báo sample data.
- [x] Sidebar filter + KPI + bảng + chart + methodology expander.
- [ ] Empty-state 0-row (đã code, Codex xác nhận UI).
- [ ] Responsive/polish (Codex).

## Tests
- [x] 17/17 pytest pass.

## Docs
- [x] methodology / data_dictionary / source_log / assumptions / limitations có.
- [x] Disclaimer + trạng thái sample rõ.

## Legal/ToS
- [x] SOURCE_LOG có checklist robots.txt mỗi nguồn.
- [x] Không code bypass login/captcha.
- [x] `collect_real()` chủ ý NotImplemented đến khi verify ToS.
