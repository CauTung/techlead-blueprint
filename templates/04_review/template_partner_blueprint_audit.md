# Template: Partner Blueprint Audit (5-Dimension Check)

Dùng khi đối tác đã bàn giao sẵn Blueprint (Confluence / Notion / PDF export) theo **Partner Blueprint Mode** — **KHÔNG** viết lại `docs/blueprint/` hay `00_executive_summary.md`. Thay vào đó, chạy đối soát 5 chiều này để khóa gap, blocker và tránh tính trùng giờ trước khi tách / đồng bộ `docs/tasks/`.

```markdown
# Partner Blueprint Audit — `<PROJECT_NAME>`

- **Ngày rà soát:** `YYYY-MM-DD`
- **Trạng thái:** `DRAFT (Nội bộ — chưa comment lên tracker)`
- **Nguồn đối chiếu:**
  - Blueprint đối tác: `<PATH_OR_EXPORT_FOLDER>` (snapshot `YYYY-MM-DD`, `<N>` trang)
  - SOW / BID / WBS: `<WBS_FILE_OR_LINK>` (`<BE>h BE + <FE>h FE + <QA>h QA + <PM>h PM = <TOTAL>h`)
  - Codebase hiện tại: `<BRANCH>` (commit `<SHORT_HASH>`)
  - Tracker (nếu đã có ticket): `<TRACKER_LIST_OR_LINK>` (`<N>` tasks)

---

## 1. Đối soát 5 chiều (Checklist bắt buộc)

| Chiều | Câu hỏi kiểm tra bắt buộc | Trạng thái | Phát hiện / Bằng chứng |
|---|---|:---:|---|
| **1. Blueprint ↔ SOW / Scope Delta** | Có mục nào khác SOW mà chưa được khách xác nhận bằng văn bản? Có tính năng thừa trong prototype cần ghi `Out of scope`? | `☐ OK / ☐ GAP` | `<Liệt kê # mục + file>` |
| **2. Blueprint ↔ BID / WBS** | Có hạng mục Blueprint nhắc tới nhưng không có trong BID (vd app/workflow/server-side guard)? Đã đối soát **3 cột** (`Canonical BID` \| `Current Tracker` \| `Post-Baseline Rec.`) từ **sheet WBS gốc** (không tin mù tab Summary), tách rõ khoản trừ baseline vs hạ cap, và giữ **UAT/Handover ở 100%** chưa? | `☐ OK / ☐ GAP` | `<Liệt kê task ID + WBS>` |
| **3. Blueprint ↔ Repo hiện tại (`Baseline`, Hooks & Lint)** | Nhánh tích hợp / PR trước đã dựng sẵn phần nào? Đã khấu trừ giờ chưa? Đã quét **Git Hooks** (`.husky/`, `scripts/githooks/` — regex ID tracker/email domain), **Lint Baselines** (`*baseline*.json` đóng băng dòng/chuỗi) và rule tiền tố tên file chưa? | `☐ OK / ☐ GAP` | `<File/PR/Hook/Baseline>` |
| **4. Blueprint ↔ Open Items & Calendar** | Có task nào bị thiếu đầu vào client/đội khác nhưng vẫn để `to do` / `READY`? Kỳ nghỉ lễ hoặc lịch nghỉ của approver có trùng mốc sign-off / UAT / go-live không? | `☐ OK / ☐ GAP` | `<OI-xx + khoảng ngày>` |
| **5. Blueprint ↔ Tracker Parity** | Ticket có đủ `Complexity (1–5)`, `Time estimate`, `ET-*` fields, `Out of scope`, `Internal notes`, 1-1 QA sub-ticket, và có bị gom quá béo (>2 complex / >4 static screens)? | `☐ OK / ☐ GAP` | `<Field trống / task béo>` |

---

## 2. Phân loại phát hiện theo độ ưu tiên

| Mức | Vấn đề | Bằng chứng cụ thể | Hành động đề xuất | Chủ sở hữu |
|:---:|---|---|---|---|
| **P0** | `<Chặn build / sai scope / đóng nhầm task>` | `<ID / file>` | `<Xác nhận / tách lại / đổi Readiness>` | `<PM / OD / Dev>` |
| **P1** | `<Thiếu UAT/Handover / field trống / task béo>` | `<ID / file>` | `<Tạo bổ sung / sync fields / tách task>` | `<PM / Lead>` |

---

## 3. Rà Readiness & Fallback Budget

| Task / Ticket | Readiness thật (`READY` / `BLOCKED_BY_CLIENT` / `BLOCKED_BY_TEAM`) | Blocker / Đầu vào thiếu | Nhóm AI-Discount (`-15%` sàn hay `-20..30%` code thuần) |
|---|---|---|---|
| `<TASK_ID>` | `<STATE>` | `<Chi tiết>` | `<Mức áp dụng + lý do>` |

---

## 4. Điểm kỹ thuật dễ sót cần bổ sung vào AC

- `<Ràng buộc đa thị trường / domain / fallback / schema / tracking event cần thêm trực tiếp vào AC của task liên quan>`

---

## 5. Bộ Lock Files Implementation-Ready Bắt Buộc

Dù bỏ qua viết lại `docs/blueprint/` cho khách, Partner Blueprint Mode **không dừng ở báo cáo đối soát khung** — bắt buộc có đủ:
- [ ] `docs/architecture/arb_review_report.md` — biên bản Dual ARB chạy bằng 2 subagent cold-start độc lập (live repo + raw source).
- [ ] `docs/VENDOR-DELTA.md` (hoặc `HORIZON-VENDOR-DELTA.md`) — danh sách file vendor bị đóng băng bởi `*baseline*.json` và ranh giới file được sửa/tạo mới.
- [ ] `docs/architecture/contracts/shared_registry.md` — helper/contract dùng chung, hành vi UI cốt lõi, locale namespace và bảng **Internal ↔ Partner Tracker ID Mapping** (khi Git Hook dùng tracker đối tác).
- [ ] `docs/architecture/quality_requirements.md` — ngưỡng `QR-*`, test fixtures đặc thù và danh sách edge cases cho QA.
- [ ] `docs/tasks/specs/<ID>.md` — spec chi tiết từng ticket (File Scope Create/Modify + EARS AC + `V-01`/`V-02`).
- [ ] *(Nếu repo đối tác cấm commit docs nội bộ)* **Isolated Companion Docs Workspace**: đặt tại `../<project>-docs/`, kèm `scripts/link-workspace.sh` trỏ symlink qua `.git/info/exclude` (**không sửa `.gitignore` repo đối tác**).

---

## 6. Bước tiếp theo (Draft-First Gate)

- **Chưa post comment lên tracker** trước khi Lead/user duyệt bản nháp này.
- Mọi đề xuất thay đổi scope hoặc ngân sách phải ghi kèm bằng chứng và trình bày rõ ràng cho PM.
```
