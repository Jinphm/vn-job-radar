# Source Log — VN Job Radar

Ghi lại mọi nguồn dữ liệu + trạng thái ToS. Cập nhật mỗi lần thêm/đổi nguồn.

## Current build
| Source | Type | ToS/robots checked | Access | Used? | Date | Notes |
|---|---|---|---|---|---|---|
| `sample_generator` | Synthetic | N/A | Local | ✅ | 2026-07-07 | Dữ liệu MẪU tổng hợp, seed=42. Không phải tin thật. `is_sample_data=True`. |

## Candidate real sources (CHƯA thu thập — phải verify trước)
| Source | URL | robots.txt status | API/RSS? | ToS note | Decision |
|---|---|---|---|---|---|
| TopCV | topcv.vn | ⬜ chưa kiểm | ⬜ | ⬜ | pending |
| VietnamWorks | vietnamworks.com | ⬜ chưa kiểm | ⬜ | ⬜ | pending |
| JobsGO | jobsgo.vn | ⬜ chưa kiểm | ⬜ | ⬜ | pending |
| ITviec | itviec.com | ⬜ chưa kiểm | ⬜ | ⬜ | pending |
| Public dataset (Kaggle) | — | N/A | download | check license | fallback option |

## Checklist mỗi nguồn trước khi crawl
- [ ] Đọc `https://<site>/robots.txt` — path tin tuyển dụng có bị Disallow?
- [ ] Đọc Terms of Service — có cấm scraping/automated access không?
- [ ] Có API/RSS/sitemap chính thức không? (ưu tiên).
- [ ] Xác định `Crawl-delay`; đặt throttle ≥ giá trị đó (mặc định 3–5s).
- [ ] Không có bước bypass login/captcha.
- [ ] Không lưu PII ứng viên.
- [ ] Ghi kết quả (ngày + verdict) vào bảng trên.

> **Nguyên tắc:** chưa có dòng "checked ✅ + allowed" thì không bật crawl nguồn đó.
