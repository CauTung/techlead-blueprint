# Template: Domain Spoke Specification (Cánh Đặc Tả Nghiệp Vụ Bounded Context)

> **MÔ HÌNH KIẾN TRÚC HUB-AND-SPOKE (MODULAR ARCHITECTURE SPECIFICATION)**:
> File này là mẫu chuẩn cho từng **Cánh Domain Spoke (`architecture/domains/<domain_slug>.md`)**.
> - **Nguyên tắc kế thừa**: Spoke **không định nghĩa lại DDL CSDL toàn cục hay hạ tầng mạng**. Nó trực tiếp kế thừa từ [template_master_architecture.md](./template_master_architecture.md) (`architecture/00_master_architecture.md`) và sử dụng các DTOs/Components chung từ [template_shared_registry.md](./template_shared_registry.md) (`architecture/contracts/shared_registry.md`).
> - **Thích ứng theo Hình thái Hệ thống (Dual Archetype Profiles)**:
>   * **Profile A (Full-Stack / Backend-Heavy)**: Spoke đại diện cho một **Bounded Context nghiệp vụ** (Identity, Payment, Logistics...).
>   * **Profile B (Storefront & Theme)**: Spoke đại diện cho một **Màn hình / Template Cốt lõi** (`<ROUTE_OR_TEMPLATE_1>`, `<ROUTE_OR_TEMPLATE_2>`...).
> - **Tính tổng quát (Domain-Agnostic)**: Template này cung cấp khung cấu trúc chuẩn hóa cho **MỌI lĩnh vực** (E-commerce, FinTech, SaaS, Logistics, Booking, Healthcare, AI...).
> - **Ví dụ thực tế**: Xem một ca triển khai mẫu hoàn chỉnh cho Domain E-Commerce tại [ecommerce_checkout_spoke_sample.md](../../examples/domain_samples/ecommerce_checkout_spoke_sample.md).

---

# ĐẶC TẢ CHI TIẾT DOMAIN SPOKE: <TÊN_DOMAIN_VÀ_BOUNDED_CONTEXT>

*Tài liệu đặc tả nghiệp vụ & kỹ thuật chuyên sâu theo Bounded Context.*  
*Dành cho: Tech Lead, Full-stack Developer, QA Engineer, và AI Coding Agents.*  
*Tài liệu nền tảng liên quan:*  
- **Kiến trúc trung tâm (The Hub)**: `architecture/00_master_architecture.md`
- **Hợp đồng & DTO dùng chung**: `architecture/contracts/shared_registry.md`
- **Yêu cầu nghiệp vụ tổng thể**: `01_spec.md`
- **Quy chuẩn thành phần màn hình**: [template_screen_spec.md](../03_components/template_screen_spec.md)

---

# MỤC LỤC ĐẶC TẢ DOMAIN SPOKE
1. [Tổng quan Domain & Phạm vi Bounded Context](#1-tổng-quan-domain--phạm-vi-bounded-context)
2. [Đặc tả Màn hình Chi tiết (Screen Specifications SCR-xx)](#2-đặc-tả-màn-hình-chi-tiết-screen-specifications-scr-xx)
3. [Mô hình Máy trạng thái & Quy tắc Nghiệp vụ (State Machine & BR-xx)](#3-mô-hình-máy-trạng-thái--quy-tắc-nghiệp-vụ-state-machine--br-xx)
4. [Đặc tả Giao diện Lập trình Ứng dụng (Domain API Contracts)](#4-đặc-tả-giao-diện-lập-trình-ứng-dụng-domain-api-contracts)
5. [Kiểm soát Tranh chấp Đồng thời & Khóa Tài nguyên (Domain Concurrency)](#5-kiểm-soát-tranh-chấp-đồng-thời--khóa-tài-nguyên-domain-concurrency)
6. [Ma trận Tình huống Biên & Kịch bản Xử lý Lỗi (Edge Cases E-xx)](#6-ma-trận-tình-huống-biên--kịch-bản-xử-lý-lỗi-edge-cases-e-xx)
7. [Ma trận Truy vết & Danh sách Task Triển khai (Traceability & Tasks)](#7-ma-trận-truy-vết--danh-sách-task-triển-khai-traceability--tasks)

---

# 1. TỔNG QUAN DOMAIN & PHẠM VI BOUNDED CONTEXT

* **Mã Domain**: `DOM-<XX>` (Ví dụ: `DOM-01`, `DOM-02`)
* **Tên Bounded Context**: `<Tên phân vùng nghiệp vụ>`
* **Mô tả vai trò**: `<Mô tả 1-2 câu súc tích về trách nhiệm duy nhất của domain này trong toàn bộ hệ thống>`
* **Các Actor tương tác chính**:
  - `<ACTOR_1>`: `<Vai trò và quyền hạn đối với domain này>`
  - `<ACTOR_2>`: `<Vai trò và quyền hạn đối với domain này>`
  - `SYSTEM_SCHEDULER`: `<Tiến trình nền/cronjob tự động quét và kích hoạt trạng thái>`

## 1.1. Ranh giới Quyền Hạn Dữ liệu (Data Ownership)
* **Đối với Profile A (Full-stack Backend)**:
  * **Bảng CSDL thuộc quyền ghi (Write Authority)**: `<Danh sách bảng CSDL do domain này trực tiếp mutate - xem DDL chi tiết tại The Hub 00_master_architecture.md>`.
  * **Bảng CSDL tra cứu chỉ đọc (Read-only References)**: `<Các bảng thuộc domain khác mà domain này chỉ được đọc hoặc tham chiếu qua Foreign Key>`.
* **Đối với Profile B (Storefront / Block CMS Theme)**:
  * **Custom Metadata / Structured Content làm chủ (Resource Target)**: `<NAMESPACE_KEY_OR_CONTENT_TYPE — xem Central Metadata Registry tại The Hub>`.
  * **Quyền can thiệp Client State (State & Action Authority)**: `<MUTATION_ENDPOINTS_OR_EVENTS — vd: add, update, remove, apply_rule>`.

## 1.2. Ràng buộc Bất biến của Domain (Domain Invariants)
1. `<Bất biến 1: Ràng buộc cốt lõi không thể bị phá vỡ về mặt nghiệp vụ hoặc dữ liệu>`.
2. `<Bất biến 2: Ràng buộc về công thức tính toán hoặc chuyển đổi trạng thái bắt buộc>`.

---

# 2. ĐẶC TẢ MÀN HÌNH CHI TIẾT (SCREEN SPECIFICATIONS SCR-XX)

> [!NOTE]
> Tất cả màn hình thuộc domain này đều phải có đầy đủ 5 phần: Wireframe ASCII, Section/Component, Field Dictionary, 4 UI States, và Copywriting Dictionary theo [template_screen_spec.md](../03_components/template_screen_spec.md).

## 2.1. Danh mục Màn hình trong Domain
| Mã Màn Hình | Tên Màn Hình | Route Đường Dẫn | Quyền Truy Cập (Guard) | Chức Năng Liên Quan | Task ID |
|:---:|---|---|---|:---:|:---:|
| **SCR-<A>** | `<Tên màn hình chính>` | `/<route_path>` | Public / Role Guard | `F-xx` | `TASK-xx` |
| **SCR-<B>** | `<Tên màn hình chi tiết / quản lý>` | `/<route_path>/:id` | Role Guard | `F-xx` | `TASK-xx` |

---

### MÀN HÌNH SCR-<XX>: <TÊN_MÀN_HÌNH>

#### 1. Wireframe Bố Cục ASCII (Mobile 390px & Desktop 1440px)
```
[DESKTOP VIEWPORT 1440px]
+---------------------------------------------------------------------------------+
| [HEADER / LOGO]                    [BREADCRUMB: Home > Section > (Current Page)]|
+-------------------------------------------------------+-------------------------+
| PHẦN NHẬP LIỆU / NỘI DUNG CHÍNH (SCR-XX-SEC-01)       | BẢNG TÓM TẮT / THÔNG TIN|
| [Trường nhập liệu 1]: [ Giá trị mẫu                ]  | - Thông số 1: xxx       |
| [Trường nhập liệu 2]: [ Lựa chọn danh mục      [v] ]  | - Thông số 2: yyy       |
| [Vùng nhập chi tiết]: [ Nội dung mô tả / dữ liệu   ]  |                         |
+-------------------------------------------------------+-------------------------+
| DANH SÁCH / LỰA CHỌN PHỤ TRỢ (SCR-XX-SEC-02)          | TỔNG HỢP / KẾT QUẢ      |
| (*) [x] Tùy chọn mặc định A                           | [Giá trị định lượng]    |
| ( ) [ ] Tùy chọn nâng cao B                           |                         |
|                                                       | [ HÀNH ĐỘNG CHÍNH (CTA)]|
| [ ] Đồng ý xác nhận điều kiện                         | [ Hủy / Quay lại ]      |
+-------------------------------------------------------+-------------------------+

[MOBILE VIEWPORT 390px]
+-----------------------------------+
| [=] LOGO                      (o) |
+-----------------------------------+
| BREADCRUMB: Section > Current     |
+-----------------------------------+
| [Trường nhập liệu 1]              |
| [ Giá trị mẫu                   ] |
| [Trường nhập liệu 2]              |
| [ Lựa chọn danh mục           [v]]|
+-----------------------------------+
| DANH SÁCH / TÙY CHỌN              |
| (*) [x] Tùy chọn A                |
| ( ) [ ] Tùy chọn B                |
+-----------------------------------+
| TỔNG HỢP: [Giá trị định lượng]    |
| [   HÀNH ĐỘNG CHÍNH (CTA)       ] |
| [        Hủy / Quay lại         ] |
+-----------------------------------+
```

#### 2. Danh mục Section & Component Inventory
* **`SCR-XX-SEC-01` (`<ComponentNameForm>`)**: Khối thu thập dữ liệu chính. Sử dụng các Shared DTO Forms từ `contracts/shared_registry.md`.
* **`SCR-XX-SEC-02` (`<SelectorName>`)**: Khối lựa chọn phương thức, phân loại hoặc trạng thái.
* **`SCR-XX-SEC-03` (`<SummaryPanel>`)**: Khối hiển thị thông số tổng hợp và nút kích hoạt hành động chính (Primary CTA).

#### 3. Bảng Từ Điển Form Fields & Validation Rules
| Tên Field | Input Type | Bắt Buộc | Ràng Buộc Kiểm Tra (Validation Rule & Regex) | Câu Thông Báo Lỗi (`<PROJECT_LOCALE>`) |
|---|---|:---:|---|---|
| `<primary_field>` | Text / UUID | Có | Độ dài tối thiểu X ký tự, chuẩn định dạng Regex | `<Localized error message>` |
| `<secondary_field>` | Number / Enum | Có | Giá trị số nguyên dương $> 0$ hoặc thuộc Enum danh mục | `<Localized error message>` |
| `<terms_confirmed>` | Checkbox | Có | Giá trị bắt buộc phải là `true` | `<Localized consent required message>` |

#### 4. Bốn Trạng Thái Giao Diện Bắt Buộc (The 4 UI States)
1. **Loading Skeleton State**: Hiển thị animation shimmer mô phỏng các khối nội dung và form khi đang fetching dữ liệu từ server.
2. **Empty State**: Khi danh sách hoặc dữ liệu chưa tồn tại, hiển thị component `EmptyStateWidget` kèm hình minh họa và nút hướng dẫn tạo mới.
3. **Error with Retry State**: Khi API bị ngắt kết nối hoặc timeout, hiển thị khối thông báo lỗi kèm nút `[Retry]` để gọi lại request mà không làm mất dữ liệu đã nhập.
4. **Submitting / Success Feedback**: Khi người dùng nhấn nút hành động chính, nút chuyển sang trạng thái disabled kèm spinner và khóa In-Flight cho đến khi response hoàn tất để chống bấm đúp.

#### 5. Từ Điển Copywriting Hiển Thị (`UI Copywriting Dictionary` — `<PROJECT_LOCALE>`)
| Mã Key | Chuỗi Ký Tự Chuẩn (`<PROJECT_LOCALE>`) | Ngữ Cảnh Hiển Thị |
|---|---|---|
| `btn_primary_action` | `<Localized Primary CTA Label>` | Nút hành động chính (Primary CTA) |
| `msg_action_success` | `<Localized Success Toast with Ref ID>` | Toast thông báo thành công |
| `msg_resource_conflict` | `<Localized Resource Conflict Message>` | Thông báo lỗi tranh chấp (HTTP 409) |

---

# 3. MÔ HÌNH MÁY TRẠNG THÁI & QUY TẮC NGHIỆP VỤ (STATE MACHINE & BR-XX)

## 3.1. Sơ đồ Máy Trạng Thái Thực Thể Cốt Lõi (Mermaid State Machine)
```mermaid
stateDiagram-v2
    [*] --> DRAFT : Khởi tạo bản ghi / phiên làm việc
    DRAFT --> PENDING_VERIFICATION : Người dùng gửi yêu cầu xác thực
    
    PENDING_VERIFICATION --> ACTIVE : Xác thực hợp lệ (Duyệt tự động hoặc thủ công)
    PENDING_VERIFICATION --> EXPIRED : Quá hạn thời gian quy định (Timeout)
    PENDING_VERIFICATION --> CANCELLED_BY_USER : Người dùng chủ động hủy
    
    ACTIVE --> PROCESSING : Kích hoạt tiến trình thực thi nghiệp vụ
    PROCESSING --> COMPLETED : Hoàn tất chu trình thành công
    PROCESSING --> FAILED : Lỗi trong quá trình xử lý (Có lý do)
    
    FAILED --> REFUNDED_OR_ROLLED_BACK : Kích hoạt rollback hoặc hoàn tài nguyên
    COMPLETED --> ARCHIVED : Quá thời hạn lưu trữ hoạt động
    
    COMPLETED --> [*]
    EXPIRED --> [*]
    REFUNDED_OR_ROLLED_BACK --> [*]
    ARCHIVED --> [*]
```

## 3.2. Ma trận Chuyển đổi Trạng thái & Điều kiện Chặn (Transition Matrix)
| Trạng Thái Ban Đầu | Sự Kiện / Hành Động | Điều Kiện Chặn (Guard Rules) | Trạng Thái Đích | Tác Vụ Phụ Kèm Theo (Side Effects) |
|---|---|---|---|---|
| `DRAFT` | Submit yêu cầu | Đầy đủ dữ liệu hợp lệ theo Field Dictionary | `PENDING_VERIFICATION` | Khóa tài nguyên tạm thời, tạo mã theo dõi, gửi thông báo. |
| `PENDING_VERIFICATION` | Xác thực thành công | Token/Payload hợp lệ, tài nguyên còn khả dụng | `ACTIVE` | Cập nhật `verified_at`, phát Domain Event tương ứng. |
| `PROCESSING` | Lỗi ngoại vi hoặc hết tài nguyên | Lỗi phát sinh từ đối tác hoặc hệ thống | `FAILED` | Ghi log kiểm toán lỗi, kích hoạt job bồi hoàn hoặc rollback. |

---

# 4. ĐẶC TẢ GIAO DIỆN LẬP TRÌNH ỨNG DỤNG (DOMAIN API CONTRACTS)

## 4.1. Danh mục API trong Domain
| Method | Endpoint | Xác Thực & Phân Quyền | Idempotency | Tóm Tắt Nhiệm Vụ |
|:---:|---|---|:---:|---|
| **POST** | `/api/v1/<resources>` | Bearer Token / Role Guard | **Bắt buộc** | Tạo mới bản ghi nghiệp vụ & Khóa tài nguyên |
| **GET** | `/api/v1/<resources>/{id}` | Bearer Token / Permission Guard | Không | Lấy thông tin chi tiết thực thể |
| **POST** | `/api/v1/<resources>/{id}/cancel` | Bearer Token / Owner | Bắt buộc | Hủy bỏ hoặc hoàn tác yêu cầu |

---

## 4.2. Chi tiết Hợp đồng API Khởi Tạo (`POST /api/v1/<resources>`)

* **Headers Bắt buộc**:
  - `Authorization: Bearer <access_token>`
  - `X-Correlation-ID: <UUIDv7 / UUIDv4>`
  - `Accept-Language: <PROJECT_LOCALE>`
  - `Idempotency-Key: <UUIDv4>` (Chống thực thi lặp lại do mạng chập chờn hoặc double click)
  - `Content-Type: application/json`

* **Request JSON Payload**:
```json
{
  "entity_code": "<ENTITY_CODE>",
  "category_id": "<UUID_V7>",
  "requested_amount": 0,
  "currency": "<ISO_4217>",
  "metadata": {
    "source": "<CLIENT_SOURCE>",
    "note": "<NOTE>"
  }
}
```

* **Phản hồi Thành công (HTTP 201 Created)**:
```json
{
  "code": "SUCCESS",
  "data": {
    "id": "<UUID_V7>",
    "code": "<ENTITY_CODE>",
    "status": "PENDING_VERIFICATION",
    "created_at": "<ISO8601_UTC_TIMESTAMP>"
  }
}
```

* **Phản hồi Lỗi Chuẩn RFC 7807 (HTTP 409 Conflict)**:
*(Xem chi tiết cấu trúc phản hồi lỗi chuẩn tại [rfc7807_problem_details.json](../../examples/code_samples/rfc7807_problem_details.json))*

---

# 5. KIỂM SOÁT TRANH CHẤP ĐỒNG THỜI & KHÓA TÀI NGUYÊN (DOMAIN CONCURRENCY)

## 5.1. Kịch bản Tranh Chấp Trọng Điểm trong Domain
* **Tài nguyên giới hạn**: `<Định danh tài nguyên bị tranh chấp - ví dụ: Số dư tài khoản, Suất đặt lịch, Tồn kho, Hạn ngạch API>`.
* **Điều kiện kích hoạt**: Nhiều phiên làm việc đồng thời gửi request tác động lên cùng 1 thực thể tại cùng 1 thời điểm $\Delta t < 100\text{ms}$.
* **Giải pháp áp dụng**: Áp dụng Khóa phân tán Redis Lua Script hoặc Database Row Lock (`SELECT FOR UPDATE`).  
*(Mã nguồn script mẫu xem tại [redis_lua_concurrency.lua](../../examples/code_samples/redis_lua_concurrency.lua))*.

---

# 6. MA TRẬN TÌNH HUỐNG BIÊN & KỊCH BẢN XỬ LÝ LỖI (EDGE CASES E-XX)

| Mã Case | Tình Huống Biên Thực Tế | Phân Loại | Hậu Quả Tiềm Ẩn | Giải Pháp Kỹ Thuật Bắt Buộc |
|:---:|---|---|---|---|
| **E-01** | Mất kết nối mạng ngay sau khi gửi request thành công phía server. | Network | Người dùng tưởng lỗi nên ấn gửi lại lần 2 (Double Action). | Bắt buộc kiểm tra `Idempotency-Key` từ Redis/DB trước khi thực thi. |
| **E-02** | Dữ liệu hết hạn trong lúc người dùng đang thao tác trên giao diện. | Time / Stale | Ghi đè trạng thái không hợp lệ. | Sử dụng Optimistic Lock qua cột `version` hoặc kiểm tra trạng thái trước khi commit. |
| **E-03** | Dữ liệu bị giả mạo giá trị định lượng qua API request. | Security | Xâm nhập trái phép / Sai lệch giá trị. | Backend tính toán lại 100% dựa trên database snapshot, không tin cậy client payload. |

---

# 7. MA TRẬN TRUY VẾT & DANH SÁCH TASK TRIỂN KHAI (TRACEABILITY & TASKS)

| Mã Task | Tên Gói Task Thi Công | Chức Năng | Màn Hình | Tiêu Chí EARS | File Task Chi Tiết | Readiness | Execution |
|:---:|---|:---:|:---:|:---:|---|:---:|:---:|
| **`<TASK_01>`** | `<Tên gói Task 01>` | `F-xx` | `SCR-xx` | `<TASK_01>-AC1` | `docs/tasks/<TASK_01>-<slug>.md` *(Theo [template_task.md](../05_execution/template_task.md))* | `READY` | `NOT_STARTED` |
| **`<TASK_02>`** | `<Tên gói Task 02>` | `F-xx` | Backend | `<TASK_02>-AC1` | `docs/tasks/<TASK_02>-<slug>.md` *(Theo [template_task.md](../05_execution/template_task.md))* | `READY` | `NOT_STARTED` |
