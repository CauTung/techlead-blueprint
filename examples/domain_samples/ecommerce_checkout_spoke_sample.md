# Ví Dụ Mẫu Tham Khảo: Domain Spoke Checkout & Payment (E-Commerce)

> **MỤC ĐÍCH**: Đây là file ví dụ mẫu hoàn chỉnh (Reference Sample) mô tả một domain nghiệp vụ cụ thể (E-commerce Checkout) được xây dựng dựa trên [template_domain_spoke.md](../../templates/02_modular_architecture/template_domain_spoke.md). File này giúp Developer và AI hình dung cách áp dụng template vào một trường hợp cụ thể ngoài đời thực mà không làm bẩn tính tổng quát của template gốc.

---

# ĐẶC TẢ CHI TIẾT DOMAIN SPOKE: CHECKOUT & PAYMENT

*Mã Domain:* `DOM-03` | *Bounded Context:* `Checkout & Payment Processing`  
*Tài liệu nền tảng liên quan:*  
- **Kiến trúc trung tâm (The Hub)**: `architecture/00_master_architecture.md`
- **Hợp đồng & DTO dùng chung**: `architecture/contracts/shared_registry.md`

---

## 1. TỔNG QUAN DOMAIN & PHẠM VI
* **Mô tả vai trò**: Quản lý giỏ hàng, tính toán đơn giá & khuyến mãi, khóa giữ hàng tồn kho tạm thời, thanh toán và tạo đơn hàng.
* **Actor chính**: `END_USER` (Khách đặt hàng), `OPERATOR` (CSKH xử lý đơn), `PAYMENT_GATEWAY_WEBHOOK` (Cổng thanh toán bắn callback).
* **Bảng CSDL thuộc quyền ghi (Write Authority)**: `carts`, `orders`, `order_items`, `payment_transactions`, `stock_locks`.
* **Bảng CSDL tra cứu chỉ đọc (Read-only References)**: `users`, `products`, `vouchers`.

---

## 2. ĐẶC TẢ MÀN HÌNH MẪU (SCR-07: CHECKOUT SCREEN)

### 2.1. Wireframe Bố Cục ASCII
```
+---------------------------------------------------------------------------------+
| [LOGO]                [Stepped Progress: 1. Cart > (2. Checkout) > 3. Complete] |
+-------------------------------------------------------+-------------------------+
| THÔNG TIN GIAO HÀNG (SCR-07-SEC-01)                   | TÓM TẮT ĐƠN HÀNG        |
| Họ và tên:    [ Nguyễn Văn A                       ]  | Sản phẩm (2 món):       |
| Số điện thoại:[ 0901234567                         ]  | - Áo thun Polo x 1      |
| Địa chỉ:      [ 123 Đường Lê Lợi, P. Bến Nghé     ]  |   250.000 đ             |
| Tỉnh/Thành:   [ TP. Hồ Chí Minh                [v] ]  | - Quần Jean Slim x 1    |
| Ghi chú:      [ Giao giờ hành chính                ]  |   450.000 đ             |
+-------------------------------------------------------+-------------------------+
| PHƯƠNG THỨC THANH TOÁN (SCR-07-SEC-02)                | Tạm tính:     700.000 đ |
| (*) [x] Thanh toán khi nhận hàng (COD)                | Phí giao hàng: 30.000 đ |
| ( ) [ ] Chuyển khoản ngân hàng qua mã QR (VNPay)      | Giảm giá:     -50.000 đ |
| ( ) [ ] Thẻ tín dụng quốc tế (Visa/Mastercard)        | TỔNG CỘNG:    680.000 đ |
|                                                       |                         |
| [ ] Tôi đồng ý với Điều khoản dịch vụ và Chính sách   | [ ĐẶT HÀNG NGAY (CTA) ] |
+-------------------------------------------------------+-------------------------+
```

### 2.2. Bảng Form Fields
| Tên Field | Input Type | Bắt Buộc | Ràng Buộc Kiểm Tra (Regex) | Thông Báo Lỗi Tiếng Việt |
|---|---|:---:|---|---|
| `recipient_name` | Text | Có | 2 - 100 ký tự | `Họ và tên không được để trống và từ 2-100 ký tự.` |
| `phone_number` | Tel | Có | `^(0[3\|5\|7\|8\|9])+([0-9]{8})$` | `Số điện thoại không đúng định dạng di động Việt Nam.` |
| `payment_method` | Radio | Có | `['COD', 'VNPAY_QR', 'CREDIT_CARD']` | `Vui lòng chọn một phương thức thanh toán.` |

---

## 3. MÁY TRẠNG THÁI ĐƠN HÀNG (MERMAID)
```mermaid
stateDiagram-v2
    [*] --> DRAFT : Khởi tạo giỏ hàng
    DRAFT --> PENDING_PAYMENT : Bấm đặt hàng (Khóa kho tạm 15 phút)
    PENDING_PAYMENT --> PROCESSING : Thanh toán thành công
    PENDING_PAYMENT --> PAYMENT_EXPIRED : Quá 15 phút (Hoàn kho)
    PROCESSING --> SHIPPING : Giao cho bên vận chuyển
    SHIPPING --> DELIVERED : Khách nhận hàng thành công
    DELIVERED --> COMPLETED : Quá 7 ngày không đổi trả
    COMPLETED --> [*]
```

---

## 4. HỢP ĐỒNG API TẠO ĐƠN HÀNG (`POST /v1/checkout/orders`)
* **Headers**: `Idempotency-Key: <UUIDv4>`, `Authorization: Bearer <token>`
* **Request JSON**:
```json
{
  "shipping_address": {
    "recipient_name": "Nguyễn Văn A",
    "phone_number": "0901234567",
    "street": "123 Đường Lê Lợi",
    "ward": "Phường Bến Nghé",
    "district": "Quận 1",
    "city": "Thành phố Hồ Chí Minh",
    "country_code": "VN"
  },
  "payment_method": "COD",
  "voucher_code": "DISCOUNT50K"
}
```
* **Response 201 Created**:
```json
{
  "success": true,
  "data": {
    "order_id": "018f4a7c-6582-7f9a-9e2c-38914b13a101",
    "order_code": "ORD-20261031-8842",
    "status": "PROCESSING",
    "grand_total": 680000,
    "currency": "VND"
  }
}
```
