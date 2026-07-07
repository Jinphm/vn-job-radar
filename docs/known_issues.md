# Known Issues — VN Job Radar

Trạng thái sau iteration Fix Team (Codex review). Issue nào chưa sửa ghi rõ lý do.

## UI issues handled by Codex UI Agent
| ID | Severity | Issue | Trạng thái | Ghi chú |
|---|---|---|---|---|
| RCT-005 | Medium | Mobile 390px: sidebar mở mặc định che content | **Fixed** | `initial_sidebar_state="auto"`; mobile smoke at 390x844 confirms sidebar does not cover the hero by default. |
| RCT-006 | Low | Console warning Vega/Streamlit "Infinite extent" khi chart rỗng | **Fixed / documented** | Chart helpers drop empty/all-null data before rendering. Any remaining Streamlit/Vega warnings are documented in `docs/dashboard_qa.md` if observed during browser smoke. |
| RCT-007 | Medium | README screenshot placeholder; thiếu `docs/assets/dashboard_screenshot.png` | **Fixed** | README now embeds `docs/assets/dashboard_screenshot.png`; screenshot captured with visible SAMPLE badge/warning. |

## Data / scope decisions (Fix Team)
| ID | Severity | Issue | Quyết định |
|---|---|---|---|
| RCT-012 | Low | Parent-level specs (`REPO_STRUCTURE.md`…) mô tả cấu trúc/`config/`/`.env.example`/Kaggle link chưa tồn tại | Public root = `vn-job-radar/`. Các spec đó nằm ở thư mục cha, **ngoài public scope**, giữ làm planning artifact. Không publish. |
| — | — | `data/cleaned/*.csv` được track (không chỉ raw) | **Đã ignore (Level 4).** Repo chỉ ship `data/final/` cho demo; `raw/interim/cleaned` tái tạo deterministic bằng `python -m src.analyze` (seed=42). Lý do: tránh ship 2 bản copy của cùng dataset, giảm noise diff khi regenerate. |

## Structural / environment
- **Parent `.git` hỏng:** thư mục cha `Project/` có `.git` rỗng/không hợp lệ → `git status` ở cha vẫn fatal. Không đụng tới (có thể do harness). Public repo là `vn-job-radar/` với git init hợp lệ riêng.
- **Data là SAMPLE:** mọi số minh họa; `collect_real()` cố ý `NotImplementedError` cho tới khi `docs/source_log.md` verify ToS.

## Không có (đã sửa)
RCT-001, RCT-002, RCT-003, RCT-004, RCT-005, RCT-006, RCT-007, RCT-008, RCT-009, RCT-010, RCT-011 — xem `../CHANGELOG.md`.
