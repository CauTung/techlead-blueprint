# Template: Partner-Mode Per-Ticket Implementation Spec (`tasks/specs/<TICKET_ID>-<slug>.md`)

> **Áp dụng cho Partner Blueprint Mode:** Đặt tại `docs/tasks/specs/<TICKET_ID>-<slug>.md` (gọn `40–60` dòng, đi thẳng vào Delta cần code trên nền repo hiện hữu, ranh giới `Out of scope` và EARS AC + `V-01`/`V-02`). Không dùng cho dự án Greenfield cần Micro-DDL đầy đủ (dùng [template_task.md](./template_task.md)).

```markdown
# `<TICKET_ID>` — `<TICKET_TITLE>` (`<WBS_CODE>`)

**Tracker ID:** `<TICKET_ID>` (QA: `<QA_TICKET_ID_OR_NONE>`) · **External Commit ID:** `<PARTNER_TRACKER_ID_OR_NA>`  
**Ownership:** `Delivery | Shared` · **Complexity:** `1 - Trivial | 2 - Low | 3 - Medium | 4 - High | 5 - Very High`  
**Readiness:** `READY | BLOCKED_BY_CLIENT (OI-Cxx) | BLOCKED_BY_PARTNER (OI-Pxx) | DRAFT (CF-xx)`  
**Effort (Canonical BID / Current Tracker / Post-Baseline Rec.):** `<BID_D>/<BID_T>` · `<CUR_D>/<CUR_T>` · **`<REC_D>/<REC_T>`**  
**Baseline already built:** `<NONE | COMMIT_HASH — danh sách file/logic đã có trên nhánh tích hợp>`  
**Screens:** `<SCR-xx>` · **Domain:** [<domain_spoke>.md](../../architecture/domains/<domain_spoke>.md)

## Goal
`<1–2 câu mô tả phần Delta thực tế cần hoàn thiện và hợp đồng kỹ thuật cần khóa.>`

## Sources
- [VENDOR-DELTA.md](../../VENDOR-DELTA.md) (`<Ràng buộc baseline / frozen files liên quan>`)
- [shared_registry.md](../../architecture/contracts/shared_registry.md) (`<Helper, event, locale namespace, commit ID mapping>`)
- [quality_requirements.md](../../architecture/quality_requirements.md) (`<QR-xx, Edge cases E-xx>`)

## Baseline Already Built (Do Not Rebuild)
- `<File / module đã merge ở commit trước — chỉ tái sử dụng hoặc vá phần delta bên dưới, tuyệt đối không viết lại từ đầu.>`

## File Scope & Micro-Schema
| Action | Path | Purpose |
| --- | --- | --- |
| Create | `<path/to/new_module>` | `<Mô tả ngắn gọn trách nhiệm & contract>` |
| Modify | `<path/to/existing_file>` | `<Điểm chèn + Leakage Guard chống ảnh hưởng vùng ngoài scope>` |
| Reuse  | `<path/to/shared_helper>` | `<Hợp đồng dùng chung từ shared_registry.md>` |

## Out of scope
- `<Hạng mục do Partner sở hữu, workflow ngoài BID, hoặc trang thừa trong prototype không được code trong ticket này.>`

## Acceptance Criteria (EARS)
- **`<TICKET_ID>`-AC1:** `WHEN` `<sự kiện / ngữ cảnh>`, `THE SYSTEM SHALL` `<kết quả đo kiểm được>`.
- **`<TICKET_ID>`-AC2:** `WHEN` `<dữ liệu rỗng / lỗi mạng / chuyển vùng>`, `THE SYSTEM SHALL` `<trạng thái empty/error/fallback chuẩn, 0 console errors>`.

## Verification (`V-01` & `V-02`)
- **V-01:** `<Lệnh lint / typecheck / guard của repo>` → exit `0`.
- **V-02:** Kiểm thử thực tế các trường hợp biên liên quan trên trình duyệt / runtime ở các mốc **`375px`, `768px`, `1440px`**.

## Internal notes (Do not send to client)
- `<Đối chiếu dòng WBS gốc, lý do giảm/giữ giờ, cảnh báo xung đột CF-xx / OI-xx và khối tóm tắt để PM cập nhật lên Tracker.>`
```
