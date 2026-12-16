# Template Đặc Tả Blueprint Kỹ Thuật Đa Công Nghệ (Adaptive Deep Blueprint Template)

> **NGUYÊN TẮC THÍCH ỨNG & TINH GỌN TIER 1 (`Profile-Aware Pruning`)**: Template này là **khung năng lực kiến trúc** cho Tier 1 (`< 20 MD`). Giữ đủ 12 đề mục chương để không gãy cấu trúc tra cứu, nhưng **bắt buộc ghi `N/A — <Lý do theo Profile>` (1 dòng) và bỏ qua nội dung chi tiết cho các chương không thuộc hình thái dự án** (ví dụ: dự án `Profile B` thuần Storefront Theme **bỏ qua** `§2.3 Docker Compose`, `§5 SQL DDL`, `§6 Redis Lua/Queue` và chỉ ghi cấu hình Metadata/Client Bus/Section Contracts). Với task nội bộ nhỏ (`< 5 MD`) không cần Client Sign-Off, chuyển thẳng sang `process-task` thay vì dùng blueprint 12 chương.

---

# BLUEPRINT KỸ THUẬT: <TÊN_DỰ_ÁN>

*Tài liệu kỹ thuật chính thức · Dành cho Tech Lead, Developer và AI Coding Agent.*
*Quy chuẩn: Zero-Guesswork, Full-Stack Contract, Tech-Stack Adaptive, Exhaustive Specifications.*

---

# MỤC LỤC CHUẨN 12 CHƯƠNG
1. [Nguyên tắc thiết kế & Quy chuẩn định danh liên kết](#1-nguyên-tắc-thiết-kế--quy-chuẩn-định-danh-liên-kết)
2. [Kiến trúc hệ thống tổng thể & Hạ tầng triển khai](#2-kiến-trúc-hệ-thống-tổng-thể--hạ-tầng-triển-khai)
   * 2.1. [Sơ đồ kiến trúc C4 Container / Component](#21-sơ-đồ-kiến-trúc-c4-container--component)
   * 2.2. [Hồ sơ quyết định kiến trúc cốt lõi (ADR)](#22-hồ-sơ-quyết-định-kiến-trúc-cốt-lõi-adr)
   * 2.3. [Hạ tầng Docker Compose & Cấu hình môi trường](#23-hạ-tầng-docker-compose--cấu-hình-môi-trường)
3. [Kiến trúc chi tiết Tầng Giao diện Client (Web / Mobile)](#3-kiến-trúc-chi-tiết-tầng-giao-diện-client-web--mobile)
   * 3.1. [Cấu trúc thư mục & Điều hướng định tuyến (Routing)](#31-cấu-trúc-thư-mục--điều-hướng-định-tuyến-routing)
   * 3.2. [Chiến lược Quản lý Trạng thái & Client Cache (State & Caching)](#32-chiến-lược-quản-lý-trạng-thái--client-cache-state--caching)
   * 3.3. [Xử lý Form, Ràng buộc dữ liệu & Shared Validation](#33-xử-lý-form-ràng-buộc-dữ-liệu--shared-validation)
   * 3.4. [Vòng đời Phiên làm việc & Bảo vệ phân quyền (Auth & Guards)](#34-vòng-đời-phiên-làm-việc--bảo-vệ-phân-quyền-auth--guards)
4. [Đặc tả màn hình chi tiết (Screen Specifications SCR-01 đến SCR-n)](#4-đặc-tả-màn-hình-chi-tiết-screen-specifications-scr-01-đến-scr-n)
   * 4.1. [Danh mục màn hình tổng thể (Master Screen Inventory)](#41-danh-mục-màn-hình-tổng-thể-master-screen-inventory)
   * 4.2..n. [Đặc tả chi tiết từng màn hình (Wireframe ASCII, Component, Fields, 4 States, Copywriting)](#42n-đặc-tả-chi-tiết-từng-màn-hình)
5. [Mô hình cơ sở dữ liệu hoàn chỉnh (Database Schema / DDL)](#5-mô-hình-cơ-sở-dữ-liệu-hoàn-chỉnh-database-schema--ddl)
6. [Cơ chế Đồng thời, Khóa dữ liệu & Xử lý nền (Concurrency, Locks & Jobs)](#6-cơ-chế-đồng-thời-khóa-dữ-liệu--xử-lý-nền-concurrency-locks--jobs)
7. [Thuật toán & Quy tắc nghiệp vụ lõi (Business Algorithms & State Machine)](#7-thuật-toán--quy-tắc-nghiệp-vụ-lõi-business-algorithms--state-machine)
8. [Đặc tả giao diện lập trình ứng dụng (API Contracts)](#8-đặc-tả-giao-diện-lập-trình-ứng-dụng-api-contracts)
9. [Danh mục mã lỗi toàn hệ thống (Error Codes Catalog)](#9-danh-mục-mã-lỗi-toàn-hệ-thống-error-codes-catalog)
10. [Ma trận tình huống biên & Xử lý lỗi (Edge Cases & Failure Modes)](#10-ma-trận-tình-huống-biên--xử-lý-lỗi-edge-cases--failure-modes)
11. [Tiêu chí nghiệm thu chuẩn EARS (AC-01 đến AC-n)](#11-tiêu-chí-nghiệm-thu-chuẩn-ears-ac-01-đến-ac-n)
12. [Kế hoạch phân rã Task & Ma trận truy vết (Task Breakdown & Traceability)](#12-kế-hoạch-phân-rã-task--ma-trận-truy-vết-task-breakdown--traceability)

---

# 1. NGUYÊN TẮC THIẾT KẾ & QUY CHUẨN ĐỊNH DANH LIÊN KẾT

* **Hệ thống mã định danh truy vết 2 chiều (Bất biến & Không tái sử dụng)**:
  * Chức năng: **`F-01` $\rightarrow$ `F-n`** (Theo Spec & WBS)
  * Quy tắc nghiệp vụ: **`BR-01` $\rightarrow$ `BR-n`** (hoặc `BR-<DOMAIN>-NN`)
  * Màn hình chuẩn: **`SCR-01` $\rightarrow$ `SCR-n`** (hoặc `<AREA>-NN` nếu đa cổng; mục bỏ giữ trạng thái `Retired`)
  * Câu hỏi mở: **`OI-NN`** (Mục chưa chốt ghi `Provisional: <hành vi tạm> (OI-NN)`)
  * Tình huống biên: **`E-01` $\rightarrow$ `E-n`**
  * Tiêu chí nghiệm thu: **`AC-01` $\rightarrow$ `AC-n`**
  * Task triển khai: **`T-01` $\rightarrow$ `T-n`**
* **Nguyên tắc "Zero-Guesswork"**: Không dùng văn xuôi ước lệ; tất cả phải được mô hình hóa thành Schema, DDL, Regex, Mã giả, hoặc Bảng thông số định lượng.
* **Nguyên tắc Mặc định Nền tảng (Platform OOTB Baseline)**: Đối với hệ thống có phân hệ SaaS/PaaS/E-commerce (Shopify, BigCommerce, Magento...), mọi hành vi không mô tả trong Blueprint / Thiết kế UI đã duyệt mặc định theo OOTB; không nhắc tới ở cả hai thì mặc định Out-of-Scope.
* **Nguyên tắc Hybrid Current-State-Only (Chống Mất Trí Nhớ Dự Án)**: Tài liệu `03_blueprint.md` chỉ mô tả trạng thái hiện tại để AI Coding Agent không code nhầm logic cũ; mọi vết Before/After và lý do thay thế được lưu trong `docs/change_requests/CR-xx.md` và `ADR-xxxx` (`SUPERSEDED`).

---

# 2. KIẾN TRÚC HỆ THỐNG TỔNG THỂ & HẠ TẦNG TRIỂN KHAI

## 2.1. Sơ đồ kiến trúc C4 Container / Component
*(Vẽ sơ đồ Mermaid biểu diễn dòng chảy dữ liệu giữa Client $\leftrightarrow$ Tầng mạng/Reverse Proxy $\leftrightarrow$ Backend Services $\leftrightarrow$ Database $\leftrightarrow$ Cache/Message Broker $\leftrightarrow$ Third-party Services)*

## 2.2. Hồ sơ quyết định kiến trúc cốt lõi (ADR)
*(Bảng danh sách quyết định công nghệ: Mã ADR, Lựa chọn kỹ thuật, Bối cảnh/Lý do, Đánh đổi/Trade-offs)*

## 2.3. Hạ tầng Docker Compose & Cấu hình môi trường
*(File docker-compose.yml hoặc script khởi tạo hạ tầng chứa đầy đủ service của tech stack dự án: App, DB, Cache, Queue, Reverse Proxy, Volumes, Ports)*

---

# 3. KIẾN TRÚC CHI TIẾT TẦNG GIAO DIỆN CLIENT (WEB / MOBILE)

*(Tự động điều chỉnh theo nền tảng Frontend của dự án: Next.js / React / Vue / Nuxt / Flutter / React Native / Blade / Inertia)*

## 3.1. Cấu trúc thư mục & Điều hướng định tuyến (Routing)
*(Cây thư mục chi tiết, phân định rõ layout công khai vs layout quản trị/nội bộ, component dùng chung)*

## 3.2. Chiến lược Quản lý Trạng thái & Client Cache (State & Caching)
*(Mô hình Server State vs Client State: TanStack Query / Pinia / Redux / Zustand / BLoC; chiến lược staleTime, persistence)*

## 3.3. Xử lý Form, Ràng buộc dữ liệu & Shared Validation
*(Cơ chế validate form: Zod / Yup / Form Request theo tech stack; xử lý lỗi inline theo `<PROJECT_LOCALE>`)*

## 3.4. Vòng đời Phiên làm việc & Bảo vệ phân quyền (Auth & Guards)
*(Cơ chế lưu trữ token / session / cookie; Middleware / Route Guards bảo vệ route theo vai trò người dùng)*

---

# 4. ĐẶC TẢ MÀN HÌNH CHI TIẾT (SCREEN SPECIFICATIONS SCR-01 ĐẾN SCR-N)

## 4.1. Danh mục màn hình tổng thể (Master Screen Inventory)
*(Bảng tổng hợp 100% màn hình: Mã ID, Tên màn hình, Route, Đối tượng Actor, Function ID, Task ID)*

## 4.2..n. Đặc tả chi tiết từng màn hình
*(Áp dụng [template_screen_spec.md](../03_components/template_screen_spec.md) cho 100% màn hình. Với TỪNG MÀN HÌNH, bắt buộc phải có đủ):*
1. **Metadata & Phân quyền truy cập**
2. **Bố cục giao diện Wireframe ASCII (Mobile & Desktop)**
3. **Bảng Section & Component Inventory (Data Source API, UI component)**
4. **Bảng Form Field Dictionary (Tên field, type, validate rule, câu thông báo lỗi theo `<PROJECT_LOCALE>`)**
5. **Đủ 4 trạng thái giao diện**: *Loading skeleton, Empty state, Error retry, Timeout/Dialog*
6. **Từ điển từ ngữ hiển thị cố định (`UI Copywriting Dictionary` — `<PROJECT_LOCALE>`)**

---

# 5. MÔ HÌNH CƠ SỞ DỮ LIỆU HOÀN CHỈNH (DATABASE SCHEMA / DDL)

*(Viết trọn vẹn 100% mã nguồn DDL / Migrations tương thích trực tiếp với hệ quản trị cơ sở dữ liệu của dự án):*
* **Nếu dùng PostgreSQL**: Đầy đủ DDL SQL, `CREATE TABLE`, `CREATE TYPE AS ENUM`, chỉ mục `INDEX`, khóa ngoại `REFERENCES`, ràng buộc `CHECK`, và `EXCLUDE USING gist` (nếu có chống trùng thời gian).
* **Nếu dùng MySQL / MariaDB**: Đầy đủ DDL SQL `ENGINE=InnoDB`, `utf8mb4`, chỉ mục `UNIQUE INDEX`, `FOREIGN KEY ON DELETE`, và cơ chế khóa dòng `SELECT FOR UPDATE`.
* **Nếu dùng MongoDB / NoSQL**: Cấu trúc Document JSON Schema Validation (`$jsonSchema`), Collection indices, Atomic operators.
* **Luôn có**: Cột snapshot dữ liệu giao dịch và cơ chế Optimistic Locking (`version` / `updated_at`).

---

# 6. CƠ CHẾ ĐỒNG THỜI, KHÓA DỮ LIỆU & XỬ LÝ NỀN (CONCURRENCY, LOCKS & JOBS)

*(Lựa chọn giải pháp phù hợp với kiến trúc dự án):*
* **Cơ chế Khóa chống xung đột (Locking Mechanism)**:
  * Nếu có Redis: Cấu trúc khóa, TTL, và mã nguồn Lua Script nguyên tử (`acquire_lock`, `release_lock`).
  * Nếu dùng DB Locking: Cơ chế Pessimistic Lock (`SELECT ... FOR UPDATE`) hoặc Optimistic Lock qua cột `version`.
  * Nếu dùng Distributed Lock: Redlock, SQS FIFO, hoặc Message Queue.
* **Xử lý nền & Hàng đợi (Background Jobs & Queues)**:
  * Công nghệ sử dụng: BullMQ, Celery, Laravel Queue, RabbitMQ, Kafka, hoặc Cron.
  * Danh sách Queues, cơ chế Retry có lũy thừa thời gian (Exponential Backoff), Dead-letter queue (DLQ).

---

# 7. THUẬT TOÁN & QUY TẮC NGHIỆP VỤ LÕI (BUSINESS ALGORITHMS & STATE MACHINE)

## 7.1. Thuật toán nghiệp vụ phức tạp (Business Algorithms)
*(Mô tả thuật toán tính toán, xếp lịch, định giá, matching, phân bổ tài nguyên bằng mã giả Pseudo-code từng bước)*

## 7.2. Ma trận chuyển đổi trạng thái (State Machine Transition Matrix)
*(Bảng chuẩn hóa: Trạng thái hiện tại, Trạng thái mới, Vai trò được phép, Điều kiện kích hoạt, Tác dụng phụ Side-effects)*

---

# 8. ĐẶC TẢ GIAO DIỆN LẬP TRÌNH ỨNG DỤNG (API CONTRACTS)

*(Áp dụng [template_api_spec.md](../03_components/template_api_spec.md) cho 100% endpoints của hệ thống):*
* Method, URL, Phân quyền
* Headers & Query/Path parameters
* Request Body JSON Schema đầy đủ
* Response Body 200/201 JSON Schema đầy đủ
* Bảng Ma trận mã lỗi (400, 401, 403, 404, 409, 422, 429, 500, 503)

---

# 9. DANH MỤC MÃ LỖI TOÀN HỆ THỐNG (ERROR CODES CATALOG)

*(Bảng tối thiểu 15-20 mã lỗi chuẩn hóa toàn diện):*
* Mã HTTP Status
* Mã định danh lỗi (Code UPPER_SNAKE_CASE)
* Nguyên nhân kỹ thuật
* **Câu thông báo hiển thị cho người dùng theo `<PROJECT_LOCALE>`**
* **Hành vi xử lý tương ứng phía Client**

---

# 10. MA TRẬN TÌNH HUỐNG BIÊN & XỬ LÝ LỖI (EDGE CASES & FAILURE MODES)

*(Bảng tối thiểu 15-20 tình huống biên chuyên sâu):*
* Mã E-xx
* Tình huống kỹ thuật (Race condition, Tranh chấp đồng thời, Mất kết nối, Timeout, Rớt mạng, Đổi thiết bị...)
* Nguyên nhân & Bối cảnh phát sinh
* Giải pháp kỹ thuật chuẩn hóa phía Server và Client

---

# 11. TIÊU CHÍ NGHIỆM THU CHUẨN EARS (AC-01 ĐẾN AC-N)

*(Danh sách 100% tiêu chí viết theo cú pháp EARS):*
* **AC-xx**: **WHEN** `<điều kiện/sự kiện>` **THE SYSTEM SHALL** `<hành vi phản hồi của hệ thống>`.

---

# 12. KẾ HOẠCH PHÂN RÃ TASK & MA TRẬN TRUY VẾT (TASK BREAKDOWN & TRACEABILITY)

## 12.1. Kế hoạch phân rã Task (Chặng 4 — `TASKS`)
*(Bảng danh sách task mỏng theo Profile — A: `4h–16h`, B: `3h–10h`, C: `3h–16h`: Mã Task, Tên Task, Input files, Output files, DoD)*

## 12.2. Ma trận truy vết yêu cầu (Traceability Matrix)
*(Bảng ma trận liên kết 2 chiều khép kín):*
* Function (F-xx) $\leftrightarrow$ Quy tắc (BR-xx) $\leftrightarrow$ Màn hình (SCR-xx) $\leftrightarrow$ API Endpoints $\leftrightarrow$ Task triển khai (T-xx) $\leftrightarrow$ Tiêu chí nghiệm thu (AC-xx).

## 12.3. Danh Mục Vấn Đề Chờ Xử Lý & Phân Định Sở Hữu (Open Items & Punch List)
*(Bảng theo dõi các điểm nghẽn kỹ thuật và quyết định đang mở theo [07_field_execution_discrepancy_rules.md](../../rules/07_field_execution_discrepancy_rules.md)):*

| ID | Hạng Mục / Vấn Đề Kỹ Thuật | Ảnh hưởng nếu chưa chốt | Người Chịu Trách Nhiệm | Tiêu Chuẩn Hoàn Tất (What "Done" Looks Like) | Trạng Thái & Nguồn Dẫn Chứng |
|:---:|---|---|---|---|---|
| `OI-01` | `<Vấn đề chờ khách xác nhận>` | `<Ảnh hưởng scope/tiến độ>` | `<Client PM>` | `<Văn bản xác nhận / Sandbox credentials>` | `WITH CLIENT` (`Meeting <YYYY-MM-DD>`) |
| `OI-02` | `<Spike / Nợ kiểm chứng nội bộ>` | `<Ảnh hưởng ADR/Rủi ro>` | `<Tech Lead>` | `<Script kiểm chứng & cập nhật ADR>` | `WITH TEAM` (`Ticket #<TICKET_ID>`) |
