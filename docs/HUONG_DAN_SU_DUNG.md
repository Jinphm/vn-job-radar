# Hướng dẫn sử dụng VN Job Radar (cho người mới hoàn toàn)

Tài liệu này dành cho người **chưa từng dùng Python hay dòng lệnh**. Làm theo từng
bước, từ trên xuống dưới. Tổng thời gian lần đầu: khoảng 15–30 phút.

> ⚠️ **Đọc trước khi dùng:** dữ liệu trong bản này là **dữ liệu mẫu tổng hợp
> (SAMPLE)** — máy tạo ra để demo phần mềm, **không phải tin tuyển dụng thật**.
> Đừng dùng bất kỳ con số nào ở đây để quyết định chọn ngành hay deal lương.
> Khi nào có dữ liệu thật, nhãn SAMPLE trên màn hình sẽ đổi thành REAL.

---

## Phần 1 — VN Job Radar là gì?

Một bảng điều khiển (dashboard) chạy trên trình duyệt, giúp nhìn thị trường việc
làm entry-level (mới ra trường) ở Việt Nam theo dữ liệu:

- Ngành nào đăng nhiều tin tuyển dụng nhất?
- Ngành nào công khai lương nhiều nhất? Lương trung vị bao nhiêu?
- Kỹ năng nào được yêu cầu nhiều nhất theo từng ngành?
- Điểm "độ hấp dẫn" 0–100 của từng ngành (công thức công khai).

Bạn KHÔNG cần biết lập trình để dùng. Chỉ cần cài đặt một lần theo Phần 2.

---

## Phần 2 — Cài đặt lần đầu (làm 1 lần duy nhất)

### Bước 2.1 — Cài Python

1. Mở trình duyệt, vào: **https://www.python.org/downloads/**
2. Bấm nút vàng **Download Python 3.x.x** (bản mới nhất là được, miễn là 3.11 trở lên).
3. Mở file vừa tải. Ở màn hình cài đặt đầu tiên:
   - **QUAN TRỌNG NHẤT:** tick vào ô **"Add python.exe to PATH"** ở dưới cùng.
     Quên bước này thì các lệnh sau sẽ báo "python is not recognized".
   - Rồi bấm **Install Now**.
4. Chờ cài xong, bấm Close.

### Bước 2.2 — Tải project về máy

Cách dễ nhất (không cần cài gì thêm):

1. Vào trang GitHub của project.
2. Bấm nút xanh **Code** → chọn **Download ZIP**.
3. Giải nén file ZIP ra một thư mục dễ nhớ, ví dụ `D:\vn-job-radar`.
   (Chuột phải file ZIP → Extract All → chọn nơi giải nén.)

> Nếu bạn đã có sẵn thư mục project trên máy (ví dụ người khác đưa), bỏ qua
> bước này — chỉ cần nhớ đường dẫn thư mục.

### Bước 2.3 — Mở "cửa sổ lệnh" (PowerShell)

1. Bấm phím **Windows**, gõ `powershell`, Enter. Một cửa sổ chữ trắng nền xanh/đen
   hiện ra — đây là nơi bạn gõ lệnh.
2. Di chuyển vào thư mục project bằng lệnh `cd` (copy nguyên dòng, sửa đường dẫn
   cho đúng máy bạn, giữ dấu nháy kép nếu đường dẫn có dấu cách):

```powershell
cd "D:\vn-job-radar"
```

Mẹo: gõ `cd ` (có dấu cách) rồi **kéo-thả thư mục** từ File Explorer vào cửa sổ
PowerShell — đường dẫn tự điền, khỏi gõ tay.

### Bước 2.4 — Cài thư viện cho project

Gõ (hoặc copy-dán) rồi Enter:

```powershell
pip install -r requirements.txt
```

Chờ 1–3 phút, chữ chạy nhiều là bình thường. Xong khi con trỏ quay về dòng nhập lệnh.

**Cài đặt xong. Từ giờ mỗi lần dùng chỉ cần Phần 3.**

---

## Phần 3 — Mở dashboard (mỗi lần dùng)

1. Mở PowerShell (như bước 2.3), vào thư mục project:

```powershell
cd "D:\vn-job-radar"
```

2. Chạy:

```powershell
streamlit run dashboard/app.py
```

3. Trình duyệt sẽ **tự mở** trang dashboard. Nếu không tự mở, tự vào địa chỉ:
   **http://localhost:8501**
4. Lần đầu chạy, Streamlit có thể hỏi email trong cửa sổ lệnh — **bấm Enter để bỏ
   qua**, không cần điền.

> Cửa sổ PowerShell phải **để nguyên đang chạy** trong lúc dùng dashboard.
> Đóng cửa sổ = tắt dashboard.

### Tắt dashboard khi dùng xong

Quay lại cửa sổ PowerShell, bấm **Ctrl + C**. Hoặc đóng luôn cửa sổ.

---

## Phần 4 — Dùng dashboard thế nào

### 4.1 Nhìn tổng thể màn hình

- **Trên cùng:** tên project + huy hiệu **SAMPLE** (nhắc bạn đây là dữ liệu mẫu)
  + ngày cập nhật + số dòng dữ liệu.
- **Cột trái (sidebar):** bộ lọc. Mọi con số/biểu đồ trên trang đều thay đổi theo
  bộ lọc này.
- **Giữa trang:** 8 thẻ (tab) nội dung. Bấm tên tab để chuyển.

### 4.2 Bộ lọc bên trái

| Bộ lọc | Ý nghĩa | Mẹo dùng |
|---|---|---|
| Ngành | Chọn ngành muốn xem | Bỏ trống = xem tất cả ngành |
| Thành phố | Lọc theo thành phố | Bỏ trống = tất cả |
| Cấp bậc | Cấp bậc (intern/entry) | Mặc định đã chọn entry + intern |
| Hình thức làm việc | Onsite / hybrid / remote | Bỏ trống = tất cả |
| Khoảng ngày đăng tin | Khoảng ngày đăng tin | Thu hẹp để xem theo giai đoạn |
| Chỉ tin công khai lương | Chỉ giữ tin có công khai lương | Tick khi muốn phân tích lương |

Dưới sidebar có mục **Bối cảnh dữ liệu**: cho biết đang xem bao nhiêu dòng sau lọc
(ví dụ `Số dòng sau lọc: 400 / 600`).

### 4.3 Từng tab làm gì

1. **Tổng quan** — bức tranh chung: tổng số tin, số ngành, số thành phố, % công
   khai lương, lương trung vị; biểu đồ số tin theo ngành/thành phố/hình thức làm việc.
   *Dùng khi:* muốn nắm nhanh "dữ liệu này có gì".
2. **Xếp hạng & Điểm** — bảng xếp hạng ngành theo điểm 0–100.
   Công thức hiện ngay trên trang: `0,50 × nhu cầu + 0,35 × lương + 0,15 × minh bạch lương`.
   Điểm là **so sánh tương đối giữa các ngành trong dữ liệu đang lọc**, không phải
   điểm tuyệt đối. *Dùng khi:* muốn so sánh nhanh các ngành với nhau.
3. **Chuẩn lương** — lương min/max/trung vị theo ngành, **chỉ tính tin có công
   khai lương**. Đơn vị: triệu VND/tháng. *Dùng khi:* muốn biết mặt bằng lương ngành.
4. **Nhu cầu kỹ năng** — kỹ năng xuất hiện nhiều nhất, tổng thể và theo ngành.
   *Dùng khi:* muốn biết nên học gì trước.
5. **Xu hướng** — phân bố tin theo ngày đăng + so sánh 2 ngành. Hiện tại chỉ
   có 1 đợt dữ liệu nên trang này **cảnh báo không kết luận xu hướng được** — đó là
   chủ ý, không phải lỗi.
6. **Khám phá dữ liệu** — xem dữ liệu thô dạng bảng: tìm kiếm, sắp xếp, và **tải về CSV**
   (mở được bằng Excel). *Dùng khi:* muốn tự vọc dữ liệu.
7. **Khuyến nghị** — gợi ý hành động thận trọng dựa trên dữ liệu đang xem.
8. **Phương pháp & Giới hạn** — cách dữ liệu được xử lý, công thức điểm, và
   danh sách giới hạn. **Nên đọc tab này ít nhất một lần.**

### 4.4 Ví dụ thao tác cụ thể

**"Ngành IT lương thế nào ở TP.HCM?"**
1. Sidebar → Ngành: chọn *Information Technology*.
2. Thành phố: chọn *Hồ Chí Minh*.
3. Vào tab **Chuẩn lương** → xem lương trung vị.
4. Nhớ: số này là SAMPLE — chỉ để xem cách công cụ hoạt động.

**"Nên học kỹ năng gì nếu chưa chọn ngành?"**
1. Xóa hết bộ lọc Ngành/Thành phố (bỏ trống).
2. Tab **Nhu cầu kỹ năng** → nhìn nhóm kỹ năng đứng đầu *nhiều ngành cùng lúc*
   (trong bản mẫu: excel, english, sql, communication).

**"Tải dữ liệu về Excel"**
1. Tab **Khám phá dữ liệu** → kéo xuống nút **Tải CSV các dòng đã lọc** → mở file bằng Excel.

---

## Phần 5 — Lỗi thường gặp và cách xử

| Hiện tượng | Nguyên nhân | Cách xử |
|---|---|---|
| `'python' is not recognized...` | Quên tick "Add to PATH" khi cài Python | Gỡ Python (Settings → Apps), cài lại, nhớ tick ô PATH |
| `'streamlit' is not recognized...` | Chưa chạy bước cài thư viện | Chạy lại `pip install -r requirements.txt` |
| `No such file or directory` khi cd | Đường dẫn gõ sai | Dùng mẹo kéo-thả thư mục vào PowerShell |
| Trang web trắng / quay mãi | Dashboard chưa khởi động xong | Chờ 10–20 giây, F5 lại trang |
| `Port 8501 is already in use` | Còn dashboard cũ đang chạy | Đóng các cửa sổ PowerShell cũ, chạy lại; hoặc chạy `streamlit run dashboard/app.py --server.port 8502` rồi vào `localhost:8502` |
| Báo thiếu file dữ liệu (`Expected data file not found`) | Thư mục `data/final/` trống | Chạy `python -m src.analyze` để tạo lại dữ liệu, rồi mở dashboard lại |
| Số liệu "nhìn sai sai" | Đang bật bộ lọc nào đó | Xem `Filtered rows` ở sidebar; xóa bớt bộ lọc |

Vẫn kẹt: chụp màn hình cửa sổ lệnh (phần chữ đỏ) và gửi cho người hỗ trợ.

---

## Phần 6 — Câu hỏi nhanh

**Số liệu này có thật không?**
Không. Toàn bộ là dữ liệu mẫu máy tạo (SAMPLE) để demo phần mềm. Huy hiệu trên
đầu trang luôn cho biết trạng thái thật của dữ liệu.

**Dùng cái này quyết định chọn ngành được không?**
Chưa. Chờ bản có dữ liệu thật (badge REAL). Kể cả khi đó, điểm số chỉ để
*khoanh vùng* lựa chọn, không thay thế việc tự tìm hiểu.

**Máy tôi có bị cài gì lạ không?**
Chỉ Python và các thư viện phân tích dữ liệu tiêu chuẩn (pandas, streamlit...).
Mã nguồn mở, xem được toàn bộ. Không thu thập dữ liệu cá nhân của bạn
(đã tắt cả thống kê sử dụng của Streamlit trong cấu hình).

**Cần mạng không?**
Chỉ cần mạng lúc cài đặt (Phần 2). Lúc dùng, dashboard chạy hoàn toàn trên máy bạn.

**Muốn hiểu công thức điểm?**
Tab *Methodology & Limitations* trong dashboard, hoặc file `docs/methodology.md`.
