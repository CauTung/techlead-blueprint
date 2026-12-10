# Quy Chuẩn 13: Chiến Lược Kiểm Thử Kiến Trúc, Công Tắc Khẩn Cấp & Kế Hoạch Quay Đầu (Test Pyramid, Feature Flags & Rollback Runbook)

Tài liệu này định nghĩa các quy chuẩn kỹ thuật bắt buộc để kiểm soát chất lượng từ khâu phát triển cục bộ đến khi phát hành lên môi trường Production, đảm bảo hệ thống có cơ chế phòng thủ đa tầng và luôn có đường lui an toàn khi xảy ra sự cố.

> [!NOTE]
> **Phạm vi áp dụng theo Archetype**:
> - **Profile A & Middleware Profile C**: Áp dụng đầy đủ Kim tự tháp kiểm thử (Unit + Integration trên Testcontainers DB thật + E2E) và Rollback Docker/DB.
> - **Profile B (Storefront/Theme)**: Thay tầng DB Testcontainers bằng Theme/Component Check + Lint + Playwright `V-02` + Feature Toggle / Theme Version Rollback.

---

## 1. KIM TỰ THÁP KIỂM THỬ TẦNG KIẾN TRÚC (THE ARCHITECTURAL TEST PYRAMID)

Mọi dự án phần mềm thiết kế theo `techlead-blueprint` bắt buộc phải phân bổ công sức kiểm thử theo tỷ lệ kim tự tháp thực chiến:

```mermaid
flowchart TD
    E2E["10% E2E UI Tests (Playwright)<br/>- Chỉ test 3-5 luồng sinh tử của người dùng<br/>- Login -> Đặt hàng -> Thanh toán -> Nhận thông báo"] --> Integration
    Integration["60% Integration Tests (CSDL & API Contracts)<br/>- Profile A/C: DÙNG TESTCONTAINERS / DB ĐỒNG NHẤT PROD<br/>- Test Transaction Snapshot, Concurrency Lock, RFC 7807"] --> Unit
    Unit["30% Pure Unit Tests<br/>- Test State Machine (Không có ngõ cụt nghiệp vụ)<br/>- Test Validation Regex, Thuật toán tính giá, Domain Invariants"]
```

### 1.1. Nguyên Tắc Kiểm Thử Tích Hợp CSDL Thật (Profile A/C — The Testcontainers Mandate)
* **TUYỆT ĐỐI CẤM**: Sử dụng SQLite in-memory để chạy kiểm thử cho backend chạy PostgreSQL/MySQL trên Production. SQLite không hỗ trợ:
  - Cột `UUID` lưu chuẩn UUIDv7, `JSONB`, `INET`.
  - Chỉ mục từng phần (Partial Index), Index `GIN/GiST`.
  - Khóa đồng thời cấp dòng (`SELECT FOR UPDATE NOWAIT`).
* **BẮT BUỘC SỬ DỤNG TESTCONTAINERS (hoặc DB Docker đồng nhất Production)**:
  - Tự động kéo container `<PRIMARY_DB>` và `<CACHE>` khi chạy lệnh test tích hợp (`<TEST_INTEGRATION_CMD>`).
  - Chạy migration thật, thực thi query thật, và tự động hủy container sau khi test xong.

### 1.2. Kiểm Thử Hợp Đồng Giao Tiếp (Contract Testing)
* Frontend và Backend bắt buộc phải chạy lệnh kiểm tra tính ăn khớp của DTO và Interface trước khi merge code vào nhánh chung:
  ```bash
  # Tự động validate schema API code thực tế với đặc tả OpenAPI / Shared Registry
  <TEST_CONTRACTS_CMD>
  ```

---

## 2. KIẾN TRÚC CÔNG TẮC KHẨN CẤP (FEATURE FLAGS & CIRCUIT KILL-SWITCH)

Khi phát hành một tính năng nhạy cảm (Cổng thanh toán mới, Module AI, Thay đổi luồng đặt hàng), nghiêm cấm việc phát hành theo kiểu "được ăn cả ngã về không" (All-or-Nothing). Bắt buộc phải bọc trong Feature Flag:

```typescript
// Ví dụ mô hình Feature Flag Controller
export async function processPayment(orderId: string, provider: string) {
  // Kiểm tra Kill-Switch khẩn cấp lưu trên Redis / Config
  const isProviderEnabled = await featureFlags.isEnabled(`payment_provider_${provider.toLowerCase()}`);
  
  if (!isProviderEnabled) {
    // Tự động giáng cấp sang cổng dự phòng trong 0ms mà không cần restart server
    return fallbackPaymentProvider(orderId);
  }

  return executePayment(orderId, provider);
}
```

* **Yêu cầu thời gian tác động (Latency Ceiling)**: Công tắc khẩn cấp phải có hiệu lực trên toàn bộ cụm server/edge trong vòng **$< 10\text{ giây}$** ngay sau khi Tech Lead hoặc Admin gạt cờ (thông qua Event Broadcast / Pub-Sub hoặc Theme Toggle).

---

## 3. KỊCH BẢN PHÁT HÀNH AN TOÀN & KẾ HOẠCH QUAY ĐẦU (ROLLBACK RUNBOOK)

Mọi kế hoạch phát hành lên Production bắt buộc phải thỏa mãn 2 chỉ số an toàn:
* **RTO (Recovery Time Objective)**: Thời gian tối đa để khôi phục hệ thống về trạng thái hoạt động bình thường khi gặp thảm họa $\le 15\text{ phút}$.
* **RPO (Recovery Point Objective)**: Mức độ mất mát dữ liệu giao dịch chấp nhận được $= 0$ bản ghi.

### 3.1. Nguyên Tắc Di Chuyển CSDL Tương Thích Ngược (Backward-Compatible Migrations)
1. Tuyệt đối không bao giờ deploy một phiên bản code $V_{N+1}$ mà câu lệnh migration của nó khiến phiên bản code cũ $V_N$ bị crash ngay lập tức.
2. Tuân thủ triệt để mô hình **Expand & Contract** (Rule 10):
   - Khi chạy migration: CSDL mới luôn hỗ trợ cả code cũ và code mới.
   - Nếu code mới bị lỗi: **Có thể Rollback phiên bản ứng dụng về bản cũ $V_N$ ngay lập tức mà KHÔNG CẦN ROLLBACK CSDL**.

### 3.2. Quy Trình 3 Bước Quay Đầu Khi Sự Cố (Emergency Rollback Protocol)
1. **Bước 1: Kích hoạt Kill-Switch / Chế độ Bảo trì Cục bộ**:
   - Nếu lỗi chỉ nằm ở 1 tính năng mới: Gạt Feature Flag để tắt riêng tính năng đó.
   - Nếu lỗi làm sập toàn bộ hệ thống: Điều hướng Load Balancer sang trang bảo trì tĩnh (Static Maintenance Page) trong vòng 60 giây.
2. **Bước 2: Rollback Ứng Dụng (Container / Code Rollback)**:
   - Triển khai lại Docker Image phiên bản ổn định gần nhất ($V_N$) qua CI/CD hoặc lệnh CLI:
     ```bash
     APP_IMAGE_TAG=<previous_stable_tag> docker compose pull app && APP_IMAGE_TAG=<previous_stable_tag> docker compose up -d app
     ```
3. **Bước 3: Hậu Kiểm Toàn Vẹn Dữ Liệu (Post-Rollback Audit)**:
   - Kiểm tra các giao dịch đang dở dang (Pending transactions) trong khoảng thời gian xảy ra sự cố.
   - Chạy script đối soát để hoàn cọc hoặc kích hoạt lại tác vụ ngầm từ Dead Letter Queue.

---

## 4. DEFINITION OF DONE 2 CẤP & CỔNG KIỂM DUYỆT ĐẦU RA AI (HUMAN GATE)

1. **Project-Wide Definition of Done (Tier 2–3)**:
   * Ngoài DoD từng task trong [template_task.md](../templates/05_execution/template_task.md), mọi dự án phải định nghĩa điều kiện hoàn tất theo từng phân hệ (Client UI đạt EARS + Device/Browser Matrix + `QR-PF/AX`; Backend/Integration đạt `QR-SC/AV/OP` + E2E flow thật; Tài liệu cập nhật khớp hiện trạng).
2. **Cổng Kiểm Duyệt Con Người Cho Đầu Ra AI (AI Output Human Gate)**:
   * Mọi mã nguồn, thiết kế, test case, copywriting hoặc cấu hình do AI Agent sinh ra **bắt buộc phải được Developer/Owner kiểm tra trực tiếp**, đối chiếu với yêu cầu gốc (`01_spec.md` / `OI-NN`) và pass đầy đủ kiểm chứng `V-01`/`V-02` trước khi merge hoặc phát hành.
   * **Tuyệt đối cấm** promote tự động đầu ra AI thẳng lên nhánh Production khi chưa qua cổng review của con người.
