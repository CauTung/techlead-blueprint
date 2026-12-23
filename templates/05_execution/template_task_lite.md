# Template: Task Specification — Lite Variant (`<= 3h` Config / Static / Onboarding)

Dùng biến thể **`LITE`** cho các task ngắn **`1h – 3h`** không có state machine phức tạp, không có API/DB migration nặng, hoặc thuần cấu hình nền tảng / cài app / trang tĩnh / onboarding (`Read Brief/Blueprint/Figma`). Với task tính năng/tương tác **`> 3h`**, dùng [template_task.md](./template_task.md) (`FULL`).

```markdown
# <TASK_ID> · <TASK_TITLE>

**Task ID:** <TASK_ID>
**Variant:** LITE
**Complexity:** 1 - Trivial | 2 - Low
**Readiness:** READY | BLOCKED_BY_CLIENT (OI-xx) | BLOCKED_BY_TASK | DRAFT
**Execution:** NOT_STARTED | IN_PROGRESS | IMPLEMENTED | VERIFIED | DONE
**Start dependencies:** <COMMA_SEPARATED_TASK_IDS_OR_NONE>
**Group:** <P0 | GROUP_LETTER> · <GROUP_NAME>
**Effort:** BE `<X>h`, FE `<Y>h`, QA `<Z>h` *(QA `0h` = không tạo QA sub-ticket riêng)*
**Baseline already built:** <NONE | SHORT_HASH / PR_REF — khấu trừ phần đã có trên branch tích hợp>
**Assignee / Window:** <OWNER_OR_TBD> · `YYYY-MM-DD` → `YYYY-MM-DD`
**Feature doc:** `<RELATIVE_PATH_TO_SPEC_OR_EXTERNAL_BLUEPRINT_LINK>`

## Goal

<1 câu ngắn gọn mô tả kết quả hoàn thành mà người dùng hoặc team nhận được.>

## Scope

- <Hạng mục cụ thể 1 (giữ ngắn gọn, kiểm chứng được)>
- <Hạng mục cụ thể 2>
- **Files / Admin area:** `<relative-path>` hoặc `<Admin settings path>`

## Out of scope

- <Hạng mục KHÔNG thuộc task này để tránh làm lố phạm vi (vd: custom workflow automation, DNS, dữ liệu do client tự nhập)>

## Acceptance criteria

| Mã AC | Tiêu chí nghiệm thu (EARS — Task-Scoped ID) | Nguồn | Check |
| --- | --- | --- | --- |
| **<TASK_ID>-AC1** | WHEN `<điều kiện>` THE SYSTEM SHALL `<hành vi>` | `<F-xx / Blueprint / Brief>` | V-01/V-02 |
| **<TASK_ID>-AC2** | WHEN `<điều kiện>` THE SYSTEM SHALL `<hành vi>` | `<F-xx / Blueprint / Brief>` | V-02 |

## Technical constraints

- <Ràng buộc nền tảng hoặc mặc định OOTB cần tuân thủ (nếu không có thì xóa mục này)>

## Verification

- **V-01 (nếu chạm code):** `<lint / typecheck / syntax check CLI>`
- **V-02 (thực địa / runtime):** `<URL kiểm thử + viewport 375px / 1440px nếu có UI, hoặc Admin config screenshot nếu thuần cấu hình>`
- **Data hygiene:** Xóa hoặc chuyển `Draft`/`Archived` mọi dữ liệu test tạm sau khi kiểm chứng.

## Internal notes (Do not send to client)

- **Nguồn ET / Đối chiếu WBS:** `<Tham chiếu dòng WBS / BID / điều chỉnh giờ nếu có>`
- **Lệch Blueprint vs BID / SOW (nếu có):** `<Ghi chú ngắn + ai cần xác nhận>`
- **QA sub-ticket:** `<LINK_QA_SUBTASK_HOẶC_NONE (QA = 0h)>`
- **Tracker sync:** `<Đã set / chưa set: Time estimate, Time Budget, Complexity, ET-* fields>`
```
