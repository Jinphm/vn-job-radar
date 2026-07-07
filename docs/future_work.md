# Future Work — VN Job Radar

## Phase 1 — Real data (thay sample)
- Verify robots.txt/ToS từng nguồn (source_log).
- Cài `collect_real()`: fetch throttled + parse; set `IS_SAMPLE_DATA_DEFAULT=False`.
- Fallback: public dataset/manual sample/API hợp pháp nếu bị chặn.
- Nâng skill extraction: regex + `config/skills_dictionary.yaml`, rồi `underthesea`/PhoBERT.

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
