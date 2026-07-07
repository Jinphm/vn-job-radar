# Future Work — VN Job Radar

Cập nhật 2026-07-07 (sau Level 4 release).

## Phase 1 — Real data (thay sample) — ĐANG Ở ĐÂY
- [x] Verify robots.txt/ToS 4 nguồn ứng viên (2026-07-07, `docs/source_log.md`):
      **cả 4 DENY** theo ToS → không scrape trực tiếp.
- [ ] Gửi email xin phép chính thức TopCV/VietnamWorks/JobsGO/ITviec
      (mục đích phi thương mại, throttle, field công khai, không PII).
      Nếu được văn bản chấp thuận → cài `collect_real()` cho nguồn đó.
- [ ] Song song: chọn public dataset có license rõ (Kaggle/open data),
      kiểm license + attribution, map về schema hiện tại.
- [ ] Khi có data thật: set `IS_SAMPLE_DATA_DEFAULT=False`, cập nhật
      `is_sample_data`/`confidence_level` từng dòng, đổi badge SAMPLE → REAL/MIXED.
- [ ] User validation: khảo sát ≥20 SV/fresh grad về pain tìm việc
      (Google Form) → tóm tắt vào `reports/final_report.md` + backlog v2.
- [ ] Nâng skill extraction: regex + `config/skills_dictionary.yaml`, rồi `underthesea`/PhoBERT.

## Phase 2 — Depth
- Thu ≥2 kỳ snapshot → mở phân tích xu hướng theo thời gian.
- Skill co-occurrence & skill→salary correlation (thận trọng nhân quả).
- So sánh vùng miền chi tiết (HN/HCM/ĐN).

## Phase 3 — Product (startup seed)
- **Career Mapping**: bản đồ nghề ↔ kỹ năng ↔ lương (tái dùng dataset này).
- Skill Gap widget: chọn ngành → kỹ năng cần → self-check.
- Report quý tự động → LinkedIn/Medium.

## Phase 4 — Scale
- B2B: talent analytics cho trường ĐH / HR.
- Public dataset versioning trên Kaggle (theo kỳ).

## Tech debt
- Sample generator tách khỏi collect khi có real collector.
- Config-driven weights cho scoring (YAML).
- CI chạy pytest (`.github/workflows/ci.yml`).
