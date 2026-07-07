# Methodology — VN Job Radar

## Scope
Đo lương, kỹ năng và nhu cầu tuyển dụng **entry-level** tại Việt Nam từ tin tuyển dụng công khai.

## ⚠️ Current data status: SAMPLE
Bản build hiện tại chạy trên **dữ liệu mẫu tổng hợp** (`is_sample_data = True`), sinh bởi `src/collect_data.py::generate_sample` với seed cố định (42). Dữ liệu **không phải** tin tuyển dụng thật. Mục đích: chạy pipeline, notebook, dashboard end-to-end trong khi phần thu thập thật chưa bật. Mọi con số trong report là **minh họa**, không phải kết luận thị trường.

## Data collection (khi bật thật)
Thứ tự bắt buộc (ToS-first):
1. Với mỗi nguồn (TopCV/VietnamWorks/JobsGO/ITviec…): đọc `robots.txt` + Terms of Service, ghi vào `docs/source_log.md`.
2. Chỉ lấy dữ liệu **công khai**; throttle ≥ 3–5s/request; User-Agent trung thực + email liên hệ; tôn trọng `Crawl-delay`.
3. Ưu tiên API/RSS/sitemap chính thức trước HTML scrape.
4. Không bypass login/captcha; không lấy PII ứng viên.
5. Fallback nếu bị chặn/ToS cấm: public dataset (ghi license), manual sample (ghi nguồn+ngày), hoặc API hợp pháp. Ghi rõ lựa chọn ở đây.

Bật thật: cài đặt `collect_data.collect_real()`, ghi raw vào `data/raw/`, set `IS_SAMPLE_DATA_DEFAULT = False` trong `config.py`.

### Kết quả verify 2026-07-07 (Phase B1)
Đã đọc robots.txt + ToS của TopCV, VietnamWorks, JobsGO, ITviec (chi tiết + trích dẫn
trong `docs/source_log.md`). **Cả 4 nguồn: DENY** — robots.txt không chặn job pages,
nhưng ToS cấm (hoặc không cho phép rõ ràng) thu thập tự động/tái sử dụng dữ liệu.
Do đó `collect_real()` chưa bật; **fallback được chọn**: (1) xin phép chính thức từng
nguồn, hoặc (2) public dataset có license rõ, hoặc (3) manual sample có ghi nguồn.
Dataset ship vẫn là SAMPLE cho tới khi một fallback hoàn tất hợp lệ.

## Processing pipeline
`collect → clean → validate → score → final` (chạy `python -m src.analyze`).
- **Clean** (`clean_data.py`): bỏ trùng `job_id`; coerce enum; số hóa lương; **USD → triệu VND** theo tỷ giá cố định (1 USD = 26.000 VND, chốt 2026-07-07); đảo `salary_min/max` nếu ngược; chuẩn hóa `skills` về JSON list; tính lại `salary_is_disclosed`.
- **Validate** (`validate_data.py`): required columns, unique key, null checks, salary range/bounds, enum, PII guard (email trong title).
- **Score** (`scoring.py`).

## Salary normalization
- Đơn vị chuẩn: **triệu VND/tháng**.
- "Thỏa thuận"/không ghi → `salary_is_disclosed=false`, min/max=null, **loại khỏi thống kê lương**.
- Phân tích lương chỉ dùng tin công khai; `salary_mid = mean(min,max)`.

## Skill extraction
Bản mẫu: skill gán sẵn theo ngành. Bản thật: regex + từ điển kỹ năng (`config/skills_dictionary.yaml`), match tiếng Việt + Anh, word-boundary; skill ngoài từ điển bị bỏ (giảm nhiễu). Nâng cấp `underthesea`/PhoBERT ở phase sau.

## Scoring model (industry attractiveness, 0–100)
`score = 0.5·demand + 0.35·pay + 0.15·transparency`
- `demand` = min-max normalize số tin theo ngành → 0–100.
- `pay` = min-max normalize median salary (tin công khai) → 0–100.
- `transparency` = tỷ lệ tin công khai lương × 100.
Điểm là **xếp hạng tương đối trong dataset hiện tại**, không phải đo tuyệt đối. Trọng số là lựa chọn thiết kế, có thể chỉnh.

**Xử lý ngành không có lương công khai (RCT-002):** nếu một ngành không có tin nào công khai lương, `median_salary = NaN`. Khi đó `pay_score` được gán **giá trị trung tính = 50** (không phải NaN) để ngành vẫn có điểm hữu hạn, xếp hạng được. Việc thiếu dữ liệu lương của ngành đó được phản ánh riêng qua `transparency_score = 0`. Công thức scoring nằm ở **một nơi duy nhất** (`src/scoring.py`); dashboard import cùng hàm `score_industries` (không có công thức thứ hai).

## Reproducibility
Seed cố định; đường dẫn qua `pathlib` (không hardcode tuyệt đối); `python -m src.analyze` tái tạo toàn bộ output.
