# Source Log — VN Job Radar

Ghi lại mọi nguồn dữ liệu + trạng thái ToS. Cập nhật mỗi lần thêm/đổi nguồn.

## Current build
| Source | Type | ToS/robots checked | Access | Used? | Date | Notes |
|---|---|---|---|---|---|---|
| `sample_generator` | Synthetic | N/A | Local | ✅ | 2026-07-07 | Dữ liệu MẪU tổng hợp, seed=42. Không phải tin thật. `is_sample_data=True`. |

## Candidate real sources — verified 2026-07-07 (ToS-first review, KHÔNG crawl)

Nguyên tắc áp dụng: **ToS override robots.txt.** robots.txt cho phép fetch một path
không có nghĩa ToS cho phép thu thập/tái sử dụng dữ liệu. Verdict dưới đây dựa trên
cả hai.

| Source | URL | robots.txt (2026-07-07) | API/RSS? | ToS note (2026-07-07) | Verdict |
|---|---|---|---|---|---|
| TopCV | topcv.vn | `User-agent: *`; Disallow chỉ các path CV/private (`/xem-cv/`, `/cv-ung-vien/`…); job pages KHÔNG bị chặn; có `sitemap.xml`; không Crawl-delay | Không có API public | ToS/Điều khoản (topcv.vn/terms-of-service; trang chặn bot đọc trực tiếp — HTTP 403): cấm dùng công cụ/bên thứ ba truy cập hệ thống để **thu thập dữ liệu** khi chưa được TopCV đồng ý | **DENY** (ToS cấm automated collection) |
| VietnamWorks | vietnamworks.com | `User-agent: *`; Disallow profile/apply/login; job listing/search KHÔNG bị chặn; có sitemap; không Crawl-delay | Không có API public | Thỏa thuận sử dụng (vietnamworks.com/thoa-thuan-su-dung): không có clause "scraping" tường minh, nhưng cấm đăng ký tài khoản tự động hàng loạt, cấm gây gián đoạn hệ thống, cấm mục đích vi phạm quy tắc/chính sách. Không có cho phép tường minh việc tái sử dụng dữ liệu | **DENY (ambiguous → conservative)** — chỉ dùng nếu có văn bản cho phép |
| JobsGO | jobsgo.vn | `Allow: /`; Disallow `/candidate*`, `/ajax*`…; job pages không bị chặn; 7 sitemaps; không Crawl-delay | Không có API public | Điều khoản (jobsgo.vn/site/term-of-service): **cấm tường minh robot/spider/thiết bị tự động** và cả thu thập thủ công để tái sử dụng khi chưa có văn bản cho phép; cấm tải bất hợp lý lên hệ thống | **DENY** (ToS cấm tường minh) |
| ITviec | itviec.com | `User-Agent: *`; chỉ Disallow `/subscriptions/new`; có sitemap; không Crawl-delay | Không có API public | Terms & Conditions (itviec.com/blog/terms-and-conditions; trang chặn bot đọc trực tiếp — HTTP 403): nội dung không được retrieve/copy/download/transmit dưới bất kỳ hình thức nào nếu chưa có **văn bản đồng ý trước**, trừ personal use hợp lý | **DENY** (cần written consent) |
| Public dataset (Kaggle/data.gov) | — | N/A | download | Phải kiểm license từng dataset (CC-BY/CC0/ODbL…) + attribution trước khi dùng | **FALLBACK được chọn** (xem quyết định dưới) |

### Quyết định 2026-07-07 (Phase B1)
- **Cả 4 nguồn ứng viên: DENY** theo nguyên tắc ToS-first. robots.txt của cả 4 đều
  không chặn job pages, nhưng ToS đều cấm (hoặc không cho phép rõ ràng) thu thập
  tự động/tái sử dụng dữ liệu → không bật `collect_real()` cho các nguồn này.
- **Đường đi tiếp theo (fallback), theo thứ tự ưu tiên:**
  1. Email xin phép chính thức từng nguồn (kèm mô tả mục đích phi thương mại,
     throttle, field công khai, không PII) — nếu được chấp thuận bằng văn bản
     thì verdict đổi thành ALLOW-with-permission.
  2. Public dataset có license rõ (Kaggle/open data) — kiểm license + attribution
     trước khi dùng; ghi vào bảng trên.
  3. Manual sample nhỏ (200–500 tin, nhập tay từ trang công khai cho mục đích
     nghiên cứu cá nhân, ghi nguồn + ngày; xem lại tính hợp lệ trước khi publish).
- Dataset ship trong repo **vẫn là SAMPLE** cho tới khi một fallback ở trên
  hoàn tất hợp lệ. `IS_SAMPLE_DATA_DEFAULT` giữ `True`.

## Checklist mỗi nguồn trước khi crawl
- [ ] Đọc `https://<site>/robots.txt` — path tin tuyển dụng có bị Disallow?
- [ ] Đọc Terms of Service — có cấm scraping/automated access không?
- [ ] Có API/RSS/sitemap chính thức không? (ưu tiên).
- [ ] Xác định `Crawl-delay`; đặt throttle ≥ giá trị đó (mặc định 3–5s).
- [ ] Không có bước bypass login/captcha.
- [ ] Không lưu PII ứng viên.
- [ ] Ghi kết quả (ngày + verdict) vào bảng trên.

> **Nguyên tắc:** chưa có dòng "checked ✅ + allowed" thì không bật crawl nguồn đó.
