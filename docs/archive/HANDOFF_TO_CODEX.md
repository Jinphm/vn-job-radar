# HANDOFF TO CODEX — VN Job Radar

> **Archived process document.** Internal agent handoff from an earlier iteration; describes the repo state at that time, not the current build. Current state: see README.md and CHANGELOG.md.

## 1. Build status (Claude Code Main Build Team đã làm)
Core project **chạy được end-to-end**:
- Repo structure đầy đủ theo spec.
- Data pipeline: `collect → clean → validate → score → final` — chạy sạch, validation PASS.
- Dataset **SAMPLE** (600 dòng, `is_sample_data=True`) ở `data/final/`.
- 5 notebook đã **execute** có output/biểu đồ.
- Baseline (pre-polish) Streamlit dashboard — headless smoke HTTP 200.
- Docs + report draft + README + LICENSE + tests (17/17 pass).

## 2. File quan trọng
| File | Vai trò |
|---|---|
| `src/config.py` | Paths + schema + hằng số (sửa `IS_SAMPLE_DATA_DEFAULT` khi có data thật) |
| `src/analyze.py` | Orchestrator pipeline (`python -m src.analyze`) |
| `src/collect_data.py` | Sample generator + `collect_real()` (NotImplemented đến khi verify ToS) |
| `src/scoring.py` | Industry score 0–100 + skill demand |
| `dashboard/app.py` | **Baseline dashboard — Codex polish tại đây** |
| `data/final/*.csv` | Dữ liệu dashboard đọc |
| `docs/*.md` | methodology, limitations, source_log… |

## 3. Cách chạy
```bash
pip install -r requirements.txt
python -m src.analyze          # tạo data/final/
pytest -q                      # 17 pass
streamlit run dashboard/app.py # dashboard
```

## 4. Dashboard hiện có gì
- Title + caption + **cảnh báo SAMPLE DATA** (giữ lại, đừng bỏ).
- Sidebar: filter ngành / thành phố / chỉ tin công khai lương.
- 4 KPI cards (số tin, số ngành, % có lương, lương trung vị).
- Chart: số tin theo ngành, median lương theo ngành, top skills.
- Bảng industry_scores + bảng dữ liệu (200 dòng).
- Expander methodology/limitations (đọc từ `docs/`).

## 5. UI/UX cần cải thiện (Codex)
- Layout đa trang (`st.navigation`/`pages/`) theo `DASHBOARD_SPEC.md` (5 trang: Overview, Salary, Skills, Trends, Methodology).
- Chart đẹp hơn (Altair/Plotly), màu nhất quán, tooltip.
- Empty-state & cảnh báo n<20 hiển thị rõ ràng.
- Responsive màn hình hẹp; theme light/dark.
- Format tiền tệ, i18n nhãn tiếng Việt.
- Thêm ảnh/GIF vào README preview.

## 6. Code areas cần review
- `src/scoring.py`: trọng số/normalize — cân nhắc đưa vào config YAML.
- `src/clean_data.py`: quy tắc salary/USD — kiểm khi có currency thật.
- `dashboard/app.py`: `load_data()` cache; xử lý khi thiếu file score.
- `collect_data.py`: **KHÔNG bật crawl thật** trước khi hoàn thành `docs/source_log.md`.

## 7. Known issues
- **Dữ liệu là SAMPLE** — mọi số minh họa, không phải thật.
- 1 snapshot → trang Trends chưa có dữ liệu thời gian thật (cần ≥2 kỳ).
- Skill extraction bản mẫu gán sẵn theo ngành (bản thật cần từ điển).
- Dashboard baseline, chưa polish; chưa có Altair/Plotly.
- Chưa deploy Streamlit Cloud.

## 8. Acceptance criteria cho Codex
- [ ] Dashboard 5 trang theo `DASHBOARD_SPEC.md`, chạy `streamlit run dashboard/app.py` không lỗi.
- [ ] Giữ cảnh báo SAMPLE DATA khi `is_sample_data` toàn True.
- [ ] 0-row filter không crash; nhóm n<20 có cảnh báo.
- [ ] Responsive + theme ổn; footer disclaimer mọi trang.
- [ ] Không phá pipeline/tests hiện có (`pytest` vẫn xanh).
- [ ] Deploy live + cập nhật README preview.
- [ ] Không đụng logic thu thập cho tới khi source_log verify xong.
