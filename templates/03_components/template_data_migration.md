# Template: Data Migration, Cleansing & Cutover Reconciliation (`data_migration.md`)

> **Áp dụng có điều kiện (Web / Profile A & Profile C Hybrid / SaaS Transfer):** Chỉ sử dụng khi dự án thực sự chuyển dữ liệu từ hệ thống nguồn cũ sang hệ thống mới (`Cross-Platform Migration` hoặc `Transfer Store / Consolidation` theo [Rule 08](../../rules/08_brownfield_legacy_adaptation_rules.md)). **Không dùng** cho `In-Place Storefront Rebuild` giữ nguyên dữ liệu tại chỗ.

```markdown
# KẾ HOẠCH DI CHUYỂN & ĐỐI SOÁT DỮ LIỆU: <TÊN_DỰ_ÁN>

* **Hệ thống Nguồn (Source — Read-Only):** `<Legacy DB / Old CMS / Source Store>`
* **Hệ thống Đích (Target):** `<New PostgreSQL / Target SaaS Store>` (tham chiếu `project.json`)
* **Hình thái Migration:** `[ One-Shot Cutover | Two-Pass (Backfill + Delta Sync) | Strangler Dual-Write ]`

---

## 1. HÀNG RÀO AN TOÀN MÔI TRƯỜNG & SCRIPT (`FAIL-CLOSED GUARDS`)

> **Nguyên tắc Sắt**: Mọi script migration bắt buộc **Read-Only trên Nguồn** và **Fail-Closed trên Đích** để không ghi nhầm lên Production đang chạy.

1. **Allowlist & Forbidden Targets**: Khai báo `ALLOWED_TARGET_HOSTS` / `FORBIDDEN_STORES` ngay đầu script (chặn cứng ghi vào Live Prod khi đang chạy UAT/Staging).
2. **Dry-Run Mặc định**: Chạy không truyền `--apply` chỉ in diff/plan và thống kê số bản ghi sẽ tạo/cập nhật; bắt buộc lưu **ID Mapping Ledger** (`source_id -> target_id`, `entity_type`, `checksum`, `migrated_at`) để chạy lại an toàn (**Idempotent Upsert**).
3. **PII & Secret Hygiene**: Tuyệt đối không dump dữ liệu thật (email/SĐT/token) vào Git hoặc môi trường Dev công khai; dùng anonymize nếu seed Staging.
4. **Khóa An Toàn Khi UAT Chứa Dữ Liệu Thật Chạy Song Song Live (`Parallel Pre-Launch Real-Data Safety Lock`)**: Nếu môi trường Đích/Transfer đã backfill khách hàng và đơn hàng thật để UAT trong khi hệ thống Nguồn vẫn đang giao dịch:
   - **Tắt toàn bộ trigger thông báo khách hàng tự động** (email/SMS xác nhận đơn, vận chuyển, tài khoản) và **ngắt kết nối CRM / Marketing / Đơn vị vận chuyển / Ad Feeds** trên môi trường Đích cho tới đúng mốc Cutover.
   - Bật cổng khóa truy cập công khai + `noindex` trong suốt giai đoạn chạy thử song song để tránh trùng lặp chỉ mục SEO với hệ thống Nguồn.
   - **Cấm tuyệt đối** thao tác sửa trạng thái, hoàn tiền, giao hàng hoặc gửi thông báo lên các giao dịch lịch sử đã migrate; mọi giao dịch kiểm thử chỉ chạy trên tài khoản/dữ liệu test trung tính đã cô lập.

---

## 2. BẢN ĐỒ ÁNH XẠ THỰC THỂ & CHUYỂN ĐỔI (`ENTITY & FIELD MAPPING`)

| Thực thể (Entity) | Nguồn (`Source Table / Resource`) | Đích (`Target Table / Resource`) | Quy tắc Ánh xạ & Chuẩn hóa (`Mapping / Transform`) | Khóa Idempotency |
|---|---|---|---|---|
| **Users / Customers** | `<old_users>` | `<users / customers>` | Chuẩn hóa email lowercase, E.164 phone; map role cũ -> RBAC mới | `legacy_user_id` / `email` |
| **Catalog / Entities** | `<old_products>` | `<products / catalog_items>` | Tách `Option1..3` / SKU chuẩn; xử lý HTML/encoding UTF-8; gán `slug` cũ | `legacy_sku` / `handle` |
| **Transactions / Orders** | `<old_orders>` | `<orders>` | **Bắt buộc giữ Snapshot** giá, thuế, địa chỉ, tiền tệ ISO-4217; đổi timestamp sang UTC | `legacy_order_number` |
| **Media / Assets** | `<old_media_urls>` | `<object_storage / files>` | Giữ thứ tự hiển thị (`position #1..#N`), verify MIME/magic-bytes, bỏ link 404 | `source_url_sha256` |

### Quy tắc Làm sạch Dữ liệu Bẩn (`Cleansing Rules`)
* **Null / Empty / Orphan FK**: `<vd: Đơn hàng thiếu user_id gắn về guest_snapshot; trim whitespace; map status=99 -> ARCHIVED>`.
* **URL Parity & `301` Redirects**: Giữ nguyên 100% URL cốt lõi (`/products/*`, `/collections/*`, `/posts/*`); mọi URL cũ bị đổi slug hoặc gỡ bỏ phải nạp bảng `301 Redirect` (loại trừ prefix bị nền tảng khóa như `/apps`, `/cart`, `/orders`).
* **Cross-Domain SEO (`hreflang`, Canonical & Legacy `noindex` Parity)**: Đảm bảo thực thể chỉ phát hành ở một thị trường không bao giờ xuất `hreflang` trỏ sang tên miền/thị trường chưa publish thực thể đó; đối chiếu và chốt quy tắc `noindex` kế thừa trước cutover.
* **External & Physical Asset Continuity (QR Codes, Static PDFs & Embedded Links)**: Kiểm kê đầy đủ các URL in trên bao bì vật lý hoặc gắn ở cổng ngoài (vd tài liệu kỹ thuật/an toàn PDF); đảm bảo mở công khai không yêu cầu đăng nhập (`HTTP 200` hoặc `301` sạch, không dính login wall).

---

## 3. LỊCH TRÌNH ĐỒNG BỘ 2 VÒNG & CỬA SỔ FREEZE (`TWO-PASS & CUTOVER WINDOW`)

1. **Vòng 1 — Initial Backfill (Trước UAT)**: Đổ toàn bộ dữ liệu lịch sử sang môi trường Đích/Transfer để QA và Client nghiệm thu trên dữ liệu thật.
2. **Vòng 2 — Delta Sync & Freeze Window (`T-24h` → `T-0`)**:
   - Đóng băng thao tác tạo/sửa dữ liệu cấu trúc (Catalog, CMS pages, Price rules) trên hệ thống Nguồn trong cửa sổ `<FREEZE_HOURS>h`.
   - Chạy Delta Sync lấy toàn bộ `customers`, `orders`, và bản ghi phát sinh `updated_at >= last_sync_cursor` từ Nguồn sang Đích.
   - Kích hoạt batch dữ liệu **Cutover-Only** (biến thể tổng hợp, reorder media, bảng `301` Redirects, DNS/Domain switch).

---

## 4. TRUY VẤN ĐỐI SOÁT & CHECKSUM (`RECONCILIATION MATRIX`)

Chỉ được phép ký **Cutover Complete** khi 100% chỉ số khớp ngưỡng `0` sai lệch:

| Hạng mục Đối soát | Cách kiểm tra Nguồn vs Đích | Ngưỡng Đạt (`Pass Gate`) | Trạng thái |
|---|---|---|---|:---:|
| **Số lượng bản ghi (`Row Count`)** | `COUNT(*)` theo từng entity & trạng thái (`active`, `archived`, `paid`) | `Delta = 0` | `[ ]` |
| **Tổng giá trị tài chính (`Financial Checksum`)** | `SUM(total_amount)` theo từng mã tiền tệ ISO-4217 trên tập đơn lịch sử | `Delta = 0.00` | `[ ]` |
| **Toàn vẹn quan hệ & Media** | `0` bản ghi mồ côi FK, `0` ảnh gãy (`HTTP != 200`), đúng thứ tự `#1` | `0 errors` | `[ ]` |
| **URL & `301` Redirect Spot-Check** | Probe mẫu Top 50 URL traffic cao + URL cũ chuyển hướng | `100% HTTP 200 / 301` | `[ ]` |
| **Tài sản/Link vật lý & Cross-Domain SEO** | Quét thực tế mẫu QR/link ngoài, kiểm tra PDF mở không cần đăng nhập & đối chiếu `hreflang` | `100% HTTP 200/301, 0 lỗi hreflang` | `[ ]` |

---

## 5. KẾ HOẠCH QUAY ĐẦU DỮ LIỆU & DỌN DẸP SAU CUTOVER (`ROLLBACK & CLEANUP`)

* **Trong cửa sổ Cutover (`<= <RTO_MIN>m`)**: Hệ thống Nguồn vẫn giữ nguyên ở chế độ Read-Only/Standby (chưa xóa/hủy); nếu đối soát thất bại, trỏ DNS/Proxy ngược về Nguồn (và replay đơn phát sinh trong cửa sổ nếu có).
* **Sau Cutover ổn định (`T+24h..T+72h`)**: Thu hồi API token / gỡ temporary migrator app/jobs, lưu trữ ID Mapping Ledger dạng Read-Only cho kiểm toán.
```
