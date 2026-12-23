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
| **2. Blueprint ↔ BID / WBS** | Có hạng mục Blueprint nhắc tới nhưng không có trong BID (vd app/workflow/server-side guard)? Có dòng WBS bị rớt, bỏ trống UAT/Handover, hoặc bị `close` không lý do? | `☐ OK / ☐ GAP` | `<Liệt kê task ID + WBS>` |
| **3. Blueprint ↔ Repo hiện tại (`Baseline`)** | Nhánh tích hợp / PR trước đã dựng sẵn phần nào (helpers, schemas, templates, structured data)? Đã khấu trừ giờ chưa hay đang tính trùng? | `☐ OK / ☐ GAP` | `<File/PR đã merge>` |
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

## 5. Bước tiếp theo (Draft-First Gate)

- **Chưa post comment lên tracker** trước khi Lead/user duyệt bản nháp này.
- Mọi đề xuất thay đổi scope hoặc ngân sách phải ghi kèm bằng chứng và trình bày rõ ràng cho PM.
```
