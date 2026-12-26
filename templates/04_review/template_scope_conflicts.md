# Template: Multi-Source Scope & Contract Conflicts Register (`tracking/scope_conflicts.md`)

> **Áp dụng cho Partner Blueprint Mode & Dự án Đa Bên (`Tier 2–3`):** Tách riêng các **mâu thuẫn trực tiếp giữa các nguồn tài liệu đã ban hành** (*Blueprint đối tác ↔ SOW / Project Charter ↔ Canonical BID / WBS ↔ Ticket trên PM Tracker ↔ Codebase `main`*) khỏi [template_open_items.md](./template_open_items.md) (`OI-*` vốn dùng cho đầu vào còn thiếu). Không mở khóa `READY` cho bất kỳ ticket nào còn vướng `CF-NN` mức `CRITICAL` / `HIGH` đang `OPEN`.

```markdown
# Scope & Contract Conflicts Register (`CF-01` – `CF-NN`) — `<PROJECT_NAME>`

- **Cập nhật lần cuối:** `YYYY-MM-DD`
- **Nguồn đối chiếu:**
  - SOW / Project Charter & Canonical BID: `<BID_FILE_AND_AUTHORITATIVE_WBS_SHEET>`
  - Blueprint / Tài liệu kỹ thuật đối tác: `<SNAPSHOT_PATH_OR_VERSION>`
  - PM Tracker: `<TRACKER_BOARD_OR_LIST>`
  - Codebase hiện tại: `<REPO_BRANCH_AND_COMMIT>`

---

## 1. Bảng Tổng Hợp Xung Đột (`Summary`)

| ID | Mức độ (`Severity`) | Chủ đề xung đột (`Topic`) | Người xử lý (`Action Owner`) | Trạng thái (`Status`) |
| --- | :---: | --- | --- | --- |
| `CF-01` | `CRITICAL` | `<Lệch quyền sở hữu hạng mục giữa SOW/Ticket và BID/WBS>` | `<PM>` | `OPEN` |
| `CF-02` | `HIGH` | `<Tính năng có trong Blueprint đối tác nhưng nằm ngoài BID/Scope>` | `<PM / Partner>` | `OPEN` |
| `CF-03` | `MEDIUM` | `<Baseline đã merge trên nhánh chính nhưng chưa khấu trừ / còn lỗi rò rỉ>` | `<Tech Lead / PM>` | `DECIDED` |

*(Trạng thái hợp lệ: `OPEN` · `DECIDED` · `RESOLVED` — mã `CF-NN` bất biến, không đánh số lại.)*

---

## 2. Chi Tiết Từng Xung Đột & Hướng Xử Lý

### `CF-01` `[CRITICAL]` — `<Tiêu đề ngắn gọn>`
- **Nguồn A (`<SOW / Ticket gốc>`):** `<Trích dẫn chính xác nội dung quy định ở Nguồn A>`.
- **Nguồn B (`<BID WBS / Blueprint đối tác / Codebase>`):** `<Trích dẫn nội dung mâu thuẫn ở Nguồn B kèm số giờ / file:line>`.
- **Tác động (`Impact`):** `<Nguy cơ làm trùng công với đối tác, bỏ sót hợp đồng kỹ thuật gắn kèm, hoặc vượt ngân sách>`.
- **Ticket bị ảnh hưởng:** `<TICKET_ID_1>, <TICKET_ID_2>`.
- **Hành động bắt buộc (`Required Action`):** `<Phương án (a) hoặc (b) rõ ràng để PM/Partner xác nhận bằng văn bản trước khi mở khóa ticket>`.
```
