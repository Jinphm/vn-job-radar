# Executive Summary — VN Job Radar

> ⚠️ **SAMPLE DATA.** Mọi số dưới đây từ **dữ liệu mẫu tổng hợp** (`is_sample_data=True`), KHÔNG phải thị trường thật. Minh họa cách report đọc khi có data thật. Không dùng để quyết định.

## Objective
Cung cấp cho SV/fresh grad Việt Nam một nguồn dữ liệu trung lập về **lương, kỹ năng, nhu cầu tuyển dụng entry-level** — thay vì quyết định theo lời đồn.

## Target users
SV năm 2–4, fresh grad, người chuyển ngành. Phụ: HR, cố vấn hướng nghiệp, trường ĐH.

## What we built (core)
Dataset chuẩn hóa + pipeline (collect→clean→validate→score) + polished 8-tab Streamlit dashboard (filter-aware, data-status badge, CSV export) + docs + tests (38 passing).

## Illustrative findings (SAMPLE — không phải thật)
- 600 tin mẫu, 8 ngành, 6 thành phố; 66,7% công khai lương; lương trung vị (tin công khai) 12,3 triệu VND.
- Xếp hạng ngành theo score (demand+pay+transparency): Marketing (73,2) > IT (68,3) > Logistics (66,8).
- Top kỹ năng: excel, english, sql, communication, canva, crm.

*(Số minh họa pipeline. Thay bằng data thật trước khi trích dẫn.)*

## Limitations
Sample data; sampling/salary bias; skill extraction phụ thuộc từ điển; 1 snapshot (chưa có xu hướng). Chi tiết `docs/limitations.md`.

## Next steps
Bật thu thập thật (ToS-first) → thay sample → report quý → Career Mapping (phase 2).
