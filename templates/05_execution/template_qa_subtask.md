# Template: QA Sub-Ticket (1-1 Paired Verification Task)

Tạo **1 QA sub-ticket cho mỗi Dev task có `QA > 0h`** (không tạo khi thuần config/schema `QA = 0h`). Đặt `Window` nối tiếp ngay sau khi task Dev hoàn tất và lên `READY_FOR_TEST`.

```markdown
# <QA_TASK_ID> · Test: <PARENT_TASK_TITLE>

**Task ID:** <QA_TASK_ID>
**Parent Task:** [<PARENT_TASK_ID>](./<PARENT_TASK_ID>-<slug>.md)
**Variant:** QA
**Complexity:** 1 - Trivial | 2 - Low | 3 - Medium | 4 - High | 5 - Very High
**Readiness:** BLOCKED_BY_TASK *(mở khóa khi Parent đạt `READY_FOR_TEST`)*
**Execution:** NOT_STARTED | IN_PROGRESS | VERIFIED | DONE
**Effort:** QA `<Z>h` *(tách riêng ngoài Dev Cap)*
**Assignee / Window:** <QA_OWNER_OR_TBD> · `YYYY-MM-DD` → `YYYY-MM-DD`

## Goal

Xác nhận task cha `<PARENT_TASK_ID>` đáp ứng đầy đủ Acceptance Criteria trên môi trường `<STAGING / DEV_ENV>` trước khi bàn giao UAT / khách hàng.

## Scope

- Viết test cases bám sát 1-1 theo `Scope` và `Acceptance criteria` của `<PARENT_TASK_ID>`.
- Chạy kiểm thử trên toàn bộ thị trường / ngôn ngữ / vai trò người dùng áp dụng (`<MARKETS_OR_ROLES>`).
- Kiểm tra tối thiểu 1 trường hợp biên (dữ liệu rỗng/thiếu field, text dài, quyền truy cập hoặc môi trường khác nhau).
- Log mọi defect trực tiếp lên **Parent Task** kèm bước tái hiện, expected vs actual và screenshot/video.

## Test matrix

| Hạng mục | Môi trường yêu cầu | Mức phủ |
| --- | --- | :---: |
| **Main browser & device** | `<VD: Desktop Chrome latest + Mobile iOS Safari latest>` | **100%** cases |
| **Secondary browsers** | `<VD: Firefox, Safari desktop>` | **~30%** cases |
| **Secondary mobile devices** | `<VD: Android current, iOS legacy model>` | **~30%** cases |

## Acceptance criteria

| Mã AC | Tiêu chí nghiệm thu | Kiểm tra |
| --- | --- | --- |
| **<QA_TASK_ID>-AC1** | Mọi AC của `<PARENT_TASK_ID>` đều có ít nhất 1 test case và kết quả ghi nhận (`Pass` / `Fail` / `Not tested`). | Test report comment |
| **<QA_TASK_ID>-AC2** | Mọi defect phát hiện đã được log lên Parent Task, re-test sau khi sửa hoặc liệt kê rõ trạng thái mở. | Linked defects |

## Dependencies

- Parent Task `<PARENT_TASK_ID>` hoàn tất dev và ở trạng thái `READY_FOR_TEST`.
- Dữ liệu mẫu / preconditions trên `<STAGING / DEV_ENV>` sẵn sàng.

## Internal notes (Do not send to client)

- **Nguồn ET / Đối chiếu WBS:** `<Tham chiếu dòng WBS / BID + công thức QA nếu điều chỉnh>`
- **Tracker sync:** `<Đã set / chưa set: Time estimate, Complexity, ET-Internal Test ET>`
```
