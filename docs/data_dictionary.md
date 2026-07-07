# Data Dictionary — vn_job_postings.csv

Grain: 1 hàng = 1 tin tuyển dụng tại thời điểm thu thập.

| Column | Type | Required | Description | Example |
|---|---|---|---|---|
| `job_id` | string | yes | Khóa chính duy nhất | `SMP00001` |
| `title` | string | yes | Tiêu đề gốc | `Junior Developer` |
| `title_normalized` | string | yes | Lowercase, bỏ dấu | `junior developer` |
| `industry` | string | yes | Ngành | `Information Technology` |
| `seniority` | enum | yes | `intern`/`entry`/`mid`/`senior`/`unknown` | `entry` |
| `salary_min` | float | no | Lương tối thiểu (triệu VND/tháng) | `10.0` |
| `salary_max` | float | no | Lương tối đa (triệu VND/tháng) | `15.0` |
| `salary_currency` | enum | yes | `VND`/`USD` (đã quy VND sau clean) | `VND` |
| `salary_is_disclosed` | bool | yes | Có công khai lương không | `true` |
| `city` | string | yes | Thành phố chuẩn hóa | `Hà Nội` |
| `work_mode` | enum | no | `onsite`/`hybrid`/`remote`/`unknown` | `onsite` |
| `skills` | JSON list string | yes | Kỹ năng lowercase | `["python","sql"]` |
| `exp_years_min` | float | no | Số năm KN tối thiểu | `0` |
| `posted_date` | date (ISO) | no | Ngày đăng | `2026-01-15` |
| `source` | string | yes | Nguồn | `sample_generator` |
| `scraped_at` | datetime (ISO) | yes | Thời điểm thu thập | `2026-07-07T00:00:00Z` |
| `is_sample_data` | bool | yes | **True = dữ liệu mẫu, không thật** | `true` |
| `confidence_level` | enum | yes | `low`/`medium`/`high` độ tin dòng | `low` |
| `notes` | string | no | Ghi chú/nguồn dòng | `SAMPLE DATA — synthetic` |

## Derived / output files
- `data/final/industry_scores.csv`: `rank, industry, n_postings, median_salary, disclosure_rate, demand_score, pay_score, transparency_score, score`.
- `data/final/skill_demand.csv`: `industry, skill, count, share_in_industry`.

## Validation thresholds
- `job_id` unique 100%.
- Null `city`/`industry`/`source`/`scraped_at` = 0 ở dữ liệu required.
- `salary_max ≥ salary_min` khi cả hai non-null.
- `salary` trong `[0, 500]` triệu VND.
- Không PII (email/SĐT) trong các cột text.
