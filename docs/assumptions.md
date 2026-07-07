# Assumptions — VN Job Radar

Phân 3 lớp: [FACT] có nguồn · [INFERENCE] suy luận · [ASSUMPTION] cần kiểm chứng.

## Data
- [ASSUMPTION] Dữ liệu mẫu phản ánh *cấu trúc* (cột, kiểu, phân bố thô) của tin thật, nhưng **giá trị không thật**. Chỉ để test pipeline.
- [ASSUMPTION] Khi thu thật, tin công khai đủ đại diện cho thị trường entry-level. Thực tế lệch theo nguồn (ITviec → IT-heavy).
- [ASSUMPTION] ~65% tin công khai lương (bản mẫu set 65%). Bản thật cần đo lại — nhiều tin "thỏa thuận".

## Salary
- [ASSUMPTION] Tỷ giá 1 USD = 26.000 VND (chốt 2026-07-07, cố định). Không phản ánh biến động.
- [INFERENCE] `salary_mid = mean(min,max)` xấp xỉ hợp lý khi range hẹp; sai lệch khi range rộng.
- [ASSUMPTION] Tin không công khai lương bị loại khỏi thống kê → có thể lệch lên nếu tin lương thấp hay giấu.

## Skills
- [ASSUMPTION] Từ điển kỹ năng bao phủ đủ; skill ngoài từ điển bị bỏ → undercount kỹ năng hiếm/mới.
- [ASSUMPTION] Một skill xuất hiện trong JD = "được yêu cầu" (không phân biệt nice-to-have vs must-have).

## Scoring
- [ASSUMPTION] Trọng số 0.5/0.35/0.15 (demand/pay/transparency) phản ánh mức quan tâm hợp lý của user SV. Có thể chỉnh.
- [INFERENCE] Min-max normalize làm điểm phụ thuộc tập hiện tại → thêm/bớt ngành đổi điểm các ngành khác.

## Macro context (từ báo cáo thị trường, [FACT])
- Thất nghiệp thanh niên 9,03% Q3/2025; 1,4tr NEET; 38% grads mất định hướng (Bao-cao-thi-truong-Viet-Nam-2026.md).
