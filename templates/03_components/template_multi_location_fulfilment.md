# Template: Multi-Location Inventory, Routing & Fulfilment Logic

> **Áp dụng có điều kiện (Domain-Agnostic)**: Chỉ sử dụng khi hệ thống có **đa kho hàng / nhiều chi nhánh / điểm nhận hàng (Click & Collect) / 3PL / ERP đồng bộ tồn kho** (Profile A hoặc Profile C Hybrid). Lưu thành một chương hoặc Domain Spoke riêng (vd: `07-inventory-fulfilment-logic.md` hoặc `architecture/domains/inventory_fulfilment.md`).

```markdown
# ĐẶC TẢ TỒN KHO ĐA ĐIỂM, ĐIỀU PHỐI & GIAO NHẬN: <TÊN_DỰ_ÁN>

* **Hệ thống giữ Chân lý Tồn kho (Source of Truth):** `<ERP / WMS / POS / Core DB>`
* **Hệ thống Điều phối Đơn hàng (Routing Hub):** `<Order Engine / SaaS Commerce / Middleware>`
* **Mạng lưới Kho & Chi nhánh:** `<N>` điểm lưu kho (`<Warehouse / 3PL>`, `<Virtual Branch nếu có>`, `<Danh sách chi nhánh / Cửa hàng>`)

---

## 1. BẢN ĐỒ ĐIỂM LƯU KHO & QUY TẮC ÁNH XẠ ĐỊNH DANH (LOCATIONS & ID MAPPING)

> **Bẫy phổ biến cần chặn**: Không bao giờ ánh xạ kho giữa ERP ↔ Storefront/3PL bằng **Tên hiển thị (Display Name)** vì tên hiển thị cho khách (Click & Collect) có thể đổi; **bắt buộc ánh xạ qua Immutable Location ID / Branch Code**.

| Mã Kho Hệ thống Đích | Mã/Tên trên ERP (Source) | Mã trên 3PL (nếu có) | Vai trò | Loại Kho (`Warehouse` / `Virtual` / `Retail Store`) |
|---|---|---|---|---|
| `<LOC_ID_1>` | `<ERP Branch A>` | `<3PL Code>` | Kho trung tâm online | `Warehouse / 3PL` |
| `<LOC_ID_2>` | `<ERP Branch B>` | `N/A` (3PL không biết) | Kho ảo / Outlet dùng chung địa chỉ kho tổng | `Virtual Branch` |
| `<LOC_ID_3>` | `<ERP Store C>` | `N/A` | Cửa hàng vật lý + điểm Pick-up | `Retail Store` |

---

## 2. THỨ TỰ ƯU TIÊN ĐIỀU PHỐI & LUẬT TÁCH ĐƠN (ROUTING PRIORITY & SPLIT SHIPMENTS)

1. **Thứ tự Ưu tiên Kho xuất hàng (Fulfilment Priority):**
   - `1.` `<Kho ưu tiên #1 (vd Kho tổng + Outlet đồng hạng)>`
   - `2.` `<Kho/Chi nhánh #2>` ... `N.` `<Chi nhánh cuối>`
2. **Luật Chấp nhận Tách đơn (Split Shipment Policy):**
   - `[ ] Ưu tiên thứ tự kho hơn gom đơn` (chấp nhận tách 1 đơn thành nhiều kiện nếu kho #1 thiếu 1 SKU) **HOẶC** `[ ] Ưu tiên gom 1 kiện tại chi nhánh đủ toàn bộ đơn`.
   - Cách tính phí vận chuyển cho đơn tách nhiều kiện (Multi-shipment Checkout): `<1 lần flat rate hay theo từng kiện>`.
3. **Ngưỡng Trừ An toàn & Tồn kho Khả dụng (`Overselling Buffer`):**
   - `Available = On-hand - Committed - Safety Buffer (<K> đơn vị hoặc per-SKU rule)`.
   - Chênh lệch quy trình khi đơn bị Hủy / Hoàn trả: `<Cộng lại kho nào? Đồng bộ ngược về ERP qua webhook hay manual?>`.

---

## 3. LOGIC NHẬN TẠI ĐIỂM (CLICK & COLLECT / PICKUP) & ĐỒNG BỘ TRẠNG THÁI

* **Mô hình Hạch toán & Điều chuyển (Accounting & Stock Transfer):**
  - Đơn Click & Collect ghi nhận doanh số về chi nhánh nào (`Virtual Online Branch` hay `Pickup Store`)?
  - Nếu cửa hàng khách chọn hết hàng, có điều chuyển nội bộ từ kho/chi nhánh khác sang không hay khóa nút Pick-up?
* **Ma trận Trạng thái Hiển thị (Phải đồng nhất 100% giữa Thiết kế UI đã duyệt PDP/Detail, Drawer & Thông báo):**

| Trạng thái Tồn kho | Màu / Huy hiệu UI | Thời gian cam kết (`SLA Window`) | Hành động cho phép |
|---|---|---|---|
| **Sẵn sàng tại điểm** (`In stock at selected store`) | Xanh lá (`Ready`) | `<SLA_READY_AT_STORE>` | Chọn Pick-up & Checkout |
| **Cần điều chuyển nội bộ** (`Transfer required`) | Cam (`Transfer`) | `<SLA_TRANSFER_WINDOW>` | Chọn Pick-up (hoặc chuyển sang Ship) |
| **Không khả dụng** (`Unavailable`) | Đỏ / Xám (`Out of stock`) | `—` | Ẩn/Khóa Pick-up tại chi nhánh này |

*(Lưu ý: Bắt buộc chốt 1 con số SLA duy nhất trên toàn bộ component — nghiêm cấm Detail/PDP ghi `<SLA_VALUE_A>` còn Drawer/Notification ghi `<SLA_VALUE_B>`.)*

---

## 4. MA TRẬN TÌNH HUỐNG BIÊN ĐA KHO (`INVENTORY & FULFILMENT EDGE CASES`)

| # | Tình huống Biên | Hậu quả nếu bỏ qua | Giải pháp Bắt buộc |
|:---:|---|---|---|
| 1 | Kho tổng & Kho ảo dùng chung địa chỉ vật lý, 3PL không nhận diện Kho ảo | 3PL từ chối file xuất hoặc đẩy sai tracking | Middleware gộp hoặc dịch mã Kho ảo sang 1 warehouse view cho 3PL |
| 2 | ERP chưa trừ tồn kho cho đến khi đơn được Fulfil (~24h trễ) | Bán lố (Oversell) hàng tồn chỉ còn 1 chiếc | Đổi trigger sang `Order Paid / Created` (hoặc giữ buffer an toàn) + webhook hủy đơn |
| 3 | Kho ảo / orphan location không xóa được trên nền tảng | Hiển thị nhầm lên màn hình chọn điểm nhận của khách | Đổi tên hoặc gắn flag ẩn ở Storefront / Filter query |
| 4 | Đổi tên hiển thị Cửa hàng trên trang Pick-up | Đứt gãy mapping đồng bộ tồn kho với ERP theo tên | Ép đồng bộ theo **Location ID** bất biến, không match bằng string Name |
```
