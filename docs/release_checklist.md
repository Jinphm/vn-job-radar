# Release Checklist — VN Job Radar

Trước khi public repo/Kaggle/report.

## Code & data
- [ ] `python -m src.analyze` chạy sạch trên máy trắng.
- [ ] `pytest -q -p no:cacheprovider` xanh.
- [ ] `data/raw/`, `data/interim/` gitignored; không commit dữ liệu nặng.
- [ ] Không secret/API key trong repo (`.env` gitignored, có `.env.example` nếu cần).
- [ ] Nếu vẫn là sample: banner "SAMPLE DATA" ở README + dashboard + report.
- [ ] **Clean artifacts trước khi zip/publish (RCT-011):**
  ```bash
  find . -type d -name __pycache__ -exec rm -rf {} + ; rm -rf .pytest_cache ; find . -name '*.pyc' -delete
  ```
- [ ] `git status` chạy sạch ở public root `vn-job-radar/`.
- [ ] `CHANGELOG.md` cập nhật mục Unreleased.

## Legal
- [ ] `source_log.md` cập nhật đầy đủ (robots.txt verdict mỗi nguồn thật).
- [ ] LICENSE code (MIT) + license data ghi rõ.
- [ ] Không PII trong dataset public.
- [ ] Disclaimer "không phải tư vấn nghề" ở mọi kênh.

## Docs
- [ ] README hoàn chỉnh, link live + Kaggle + report đúng.
- [ ] methodology/limitations phản ánh đúng data thực tế lúc release.
- [ ] data_dictionary khớp cột.

## Dashboard
- [ ] Deploy Streamlit Cloud, link sống.
- [ ] 0-row không crash; filter đúng.

## Report
- [ ] Số khớp dataset (spot-check 5 số).
- [ ] Mỗi figure có caption nguồn + n.

## Validation
- [ ] ≥20 phản hồi Google Form.
- [ ] Backlog v2 ghi ≥3 cải tiến.

## Final audit
- [ ] `docs/final_audit.md` verdict = DONE (theo FINAL_AUDIT_CRITERIA.md).
