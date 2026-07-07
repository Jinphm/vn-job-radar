# VN Job Radar — Final Report (draft)

> ⚠️ **SAMPLE DATA.** Dữ liệu tổng hợp, không phải thị trường thật. Report này minh họa cấu trúc; thay số bằng data thật trước khi public.

## 1. Project objective
Giúp SV/fresh grad VN quyết định ngành, kỹ năng, kỳ vọng lương dựa trên dữ liệu tin tuyển dụng công khai thay vì lời đồn. Bối cảnh: thất nghiệp thanh niên 9,03% (Q3/2025), 1,4 triệu NEET, 38% grads mất định hướng [S1].

> Mọi số vĩ mô trong report này (không thuộc dataset) đều gắn nguồn ở **§9 Sources** và trỏ tới file nguồn nằm trong repo (`docs/sources/`).

## 2. Target users
- Primary: SV năm 2–4, fresh grad, người chuyển ngành.
- Secondary: HR, cố vấn hướng nghiệp, trường ĐH.
- JTBD: ngành nào tuyển thật? lương entry-level thực tế? kỹ năng cần học? so sánh ngành/thành phố?

## 3. Methodology (tóm tắt)
Pipeline `collect → clean → validate → score → final`. Lương quy về triệu VND/tháng; tin không công khai lương bị loại khỏi thống kê lương. Skill chuẩn hóa lowercase. Score ngành 0–100 = 0.5·demand + 0.35·pay + 0.15·transparency. Chi tiết `docs/methodology.md`. **Data hiện là sample.**

## 4. Dataset overview
- 600 tin (mẫu), 8 ngành, 6 thành phố, 1 snapshot (2026 H1).
- 18 cột + provenance (`is_sample_data`, `confidence_level`, `notes`).
- 66,7% tin công khai lương.

## 5. Key insights (ILLUSTRATIVE — sample)
| # | Insight (minh họa) |
|---|---|
| 1 | Xếp hạng ngành: Marketing 73,2 · IT 68,3 · Logistics 66,8 · Design 63,1. |
| 2 | IT có median salary cao nhất (16,5 tr) dù số tin không nhiều nhất. |
| 3 | Kỹ năng nền tảng xuyên ngành: **excel, english, sql, communication**. |
| 4 | Customer Service điểm thấp nhất (8,4): lương + transparency thấp. |

*Mỗi bảng/biểu đồ khi public phải kèm caption: nguồn + cỡ mẫu + giới hạn.*

## 6. Limitations
Sample data; sampling/salary bias; skill undercount; 1 snapshot → chưa có xu hướng; score tương đối. Chi tiết `docs/limitations.md`.

## 7. Recommendations (cho user, khi có data thật)
- Học kỹ năng nền tảng xuyên ngành trước (excel/english/sql) — đòn bẩy rộng.
- Đối chiếu lương JD với thực nhận (JD thường là trần).
- Dùng score để *khoanh vùng*, không phải chọn cứng.

## 8. Next steps
Bật collect thật (ToS-first) → thay sample → thu ≥2 kỳ → report quý → Career Mapping. Xem `docs/future_work.md`.

## 9. Sources
Nguồn cho mọi số vĩ mô ngoài dataset (RCT-008 — nguồn nằm trong repo, truy được):

- **[S1]** Thất nghiệp thanh niên 9,03% (Q3/2025); 1,4 triệu NEET; 38% grads mất định hướng — *Báo cáo nghiên cứu thị trường Việt Nam 2025–2026*, Mục 1 & 6–7. File trong repo: [`docs/sources/vietnam-market-report-2026.md`](../docs/sources/vietnam-market-report-2026.md). Nguồn gốc trong báo cáo đó: GSO/Indoneo (thất nghiệp trẻ), Vietnam Briefing (job market).

> Nếu không muốn giữ số vĩ mô, có thể bỏ §1 câu bối cảnh — nhưng khi giữ thì phải có [S1] như trên. Số trong bảng §5 là từ **dataset mẫu**, không cần nguồn ngoài (nhưng là SAMPLE).

## Appendix
Nguồn: `docs/source_log.md`. Từ điển dữ liệu: `docs/data_dictionary.md`. Assumptions: `docs/assumptions.md`.
