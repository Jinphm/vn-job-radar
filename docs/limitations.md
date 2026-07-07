# Limitations — VN Job Radar

## 1. Dữ liệu hiện là MẪU (quan trọng nhất)
`is_sample_data = True` cho mọi dòng. Dữ liệu **synthetic**, không phải tin tuyển dụng thật. **Không dùng số hiện tại để ra quyết định thị trường.** Mọi biểu đồ/insight là minh họa pipeline.

## 2. Sampling bias (khi có data thật)
- Nguồn lệch ngành (ITviec IT-heavy, TopCV văn phòng-heavy).
- Tin online bỏ sót thị trường tuyển offline/qua quan hệ.
- Thành phố lớn (HN/HCM) over-represented.

## 3. Salary bias
- Nhiều tin "thỏa thuận" bị loại → mẫu lương thiên về tin chịu công khai.
- Range lương JD thường là mức trần marketing, không phải mức trả thật.
- Quy USD→VND theo tỷ giá cố định.

## 4. Skill extraction
- Phụ thuộc độ phủ từ điển; kỹ năng mới/hiếm bị undercount.
- Không phân biệt must-have vs nice-to-have.
- Đồng nghĩa/viết tắt tiếng Việt dễ miss.

## 5. Scoring
- Điểm là xếp hạng tương đối trong dataset, không phải đo tuyệt đối.
- Nhạy với trọng số & với việc thêm/bớt ngành (min-max).
- Ngành không có lương công khai được gán `pay_score` trung tính (50) thay vì loại/NaN (RCT-002). Hệ quả: một ngành thiếu dữ liệu lương có thể được điểm pay "trung bình" không phản ánh lương thật — đọc kèm `transparency_score` (=0 với ngành đó).

## 6. Temporal
- Bản mẫu 1 snapshot → **không** kết luận xu hướng theo thời gian được (cần ≥2 kỳ).

## 7. Not advice
Không phải tư vấn nghề nghiệp/lương chính thức. Tham khảo, không thay khảo sát trực tiếp.
