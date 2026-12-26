# Template: Tracker Scope & 3-Column Effort Reconciliation Map (`tasks/tracker_scope_map.md`)

> **Áp dụng cho Partner Blueprint Mode (hoặc Dự án Brownfield đã có sẵn ticket trên PM Tracker):** Khi PM/đối tác đã tạo sẵn hệ thống ticket, **không** sinh trùng một `backlog.md` mã mới gây lệch ID. Dùng bảng đối soát 3 cột này để kiểm toán ngân sách, phân định ranh giới sở hữu, gắn Readiness thật và chạy kiểm tra tự động qua `python3 <SKILL>/scripts/verify_backlog.py --partner-map docs/tasks/tracker_scope_map.md --check-all`.

```markdown
# Tracker Scope & Effort Reconciliation Map — `<PROJECT_NAME>`

- **Canonical BID / WBS:** `<BID_FILENAME>` — đọc trực tiếp từ **sheet WBS chi tiết** (`<BE>h BE + <FE>h FE + <QA>h QA + <PM>h PM = <TOTAL>h`; không tin mù tab Summary nếu lệch công thức).
- **Codebase Baseline:** `<BRANCH>` (commit `<SHORT_HASH>`)
- **Quy tắc Phân bổ & Quỹ Dự phòng (`Build Cap vs Fixed 100% Buckets`):**
  - **Nhóm Task Build:** Phân bổ mục tiêu trung bình `~70%` / trần tối đa **`<= <DEV_CAP_PCT>%` Dev** (mặc định `80%`, giữ fallback tối thiểu `>= 15%`/task) để PM giữ quỹ dự phòng `20–30%`.
  - **Nhóm Cố định (`UAT / Regression` & `Handover / Cutover`):** Giữ nguyên **`100%` theo Canonical BID** (không áp AI-discount lên quỹ ổn định & bàn giao).
  - **Chống trừ trùng:** Ba cột `Canonical BID` | `Current Tracker` | `Post-Baseline Rec.` đứng độc lập; tách bạch phần khấu trừ code đã có trên nhánh tích hợp (`Baseline credit`) với phần điều chỉnh về trần `<DEV_CAP_PCT>%`.

---

## 1. Bảng Đối Soát Ticket Thực Thi (`Delivery & Partner Inventory`)

| Tracker ID | Title (WBS) | Ownership | Canonical BID (`d/t`) | Current Tracker (`d/t`) | Post-Baseline Rec. (`d/t`) | Baseline Built | Readiness | Spec / Flags |
| --- | --- | --- | :---: | :---: | :---: | :---: | --- | --- |
| `<T-101>` | `<Foundation, Tokens & Guards (WBS 1.1)>` | **Delivery** | `6 / 1` | `4.5 / 0.9` | `4.5 / 0.9` | `20%` | `READY` | [T-101](specs/T-101-foundation.md) |
| `<T-102>` | `<Core Interactive Module (WBS 2.1)>` | **Delivery** | `10 / 2` | `11 / 1.8` | `7.5 / 1.8` | `0%` | `BLOCKED_BY_CLIENT (OI-C01)` | [T-102](specs/T-102-core-module.md), `CF-02` |
| `<T-103>` | `<Data Migration (WBS 3.1)>` | **Partner** | `8 / 2` | `0 / 0` | `0 / 0` | `—` | `PARTNER_OWNED` | `CF-01` (ghi rõ comment bàn giao) |
| `<T-901>` | `<Cross-Feature Regression & UAT (WBS 9.1)>` | **Delivery** | `7 / 3` | `7 / 3` | `7 / 3` | `—` | `DRAFT` | `100%` Fixed Stabilization Bucket |
| `<T-902>` | `<Release Handover & Cutover Support (WBS 9.2)>` | **Shared** | `1 / 1` | `1 / 1` | `1 / 1` | `—` | `DRAFT` | `100%` Fixed Handover Bucket |

*(Quy ước `d/t` = `Dev hours / QA Test hours`; `Ownership`: `Delivery` · `Partner` · `Shared` · `Out of Scope`.)*

---

## 2. Tổng Hợp Đối Soát Ngân Sách (`Budget Reconciliation Summary`)

| Nhóm Phạm Vi (`Scope Bucket`) | Canonical BID (`d / t`) | Current Tracker (`d / t`) | Post-Baseline Rec. (`d / t`) | Ghi chú đối soát |
| --- | :---: | :---: | :---: | --- |
| **Build Tasks** *(loại trừ hạng mục Partner)* | `<B_DEV> / <B_QA>` | `<C_DEV> / <C_QA>` | **`<R_DEV> / <R_QA>`** | `<= <DEV_CAP_PCT>%` Dev (`<X>h` Baseline credit + `<Y>h` Cap adjustment) |
| **Fixed Stabilization (`UAT` + `Handover`)** | `<U_DEV> / <U_QA>` | `<CU_DEV> / <CU_QA>` | **`<U_DEV> / <U_QA>`** | Giữ nguyên **`100%`** của Canonical BID |
| **Tổng Delivery (`Build + Fixed`)** | **`<TOT_BID_D> / <TOT_BID_T>`** | `<TOT_CUR_D> / <TOT_CUR_T>` | **`<TOT_REC_D> / <TOT_REC_T>`** | Quỹ dự phòng còn lại: **`<RESERVE_D>h`** so với BID |

---

## 3. Ánh Xạ 1-1 QA Test Sub-Tickets (`QA > 0h`)

| Test Ticket ID | Parent Dev ID | Phạm vi kiểm thử (`Scope`) | Trạng thái | QA Owner |
| --- | --- | --- | --- | --- |
| `<QA-201>` | `<T-101>` | `<Foundation & Guards>` | `<OPEN>` | `<QA_NAME>` |
| `<QA-202>` | `<T-102>` | `<Core Interactive Module>` | `<OPEN>` | `<QA_NAME>` |
```
