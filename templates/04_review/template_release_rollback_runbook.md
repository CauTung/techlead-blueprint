# Template: Release Checklist, Feature Flags & Rollback Runbook (Kịch Bản Phát Hành, Công Tắc Khẩn Cấp & Kế Hoạch Quay Đầu)

File này là mẫu chuẩn bắt buộc phải lập trước mỗi đợt phát hành lên môi trường Staging/Production theo [13_test_strategy_rollback_runbook_rules.md](../../rules/13_test_strategy_rollback_runbook_rules.md).
Tài liệu lưu tại: `docs/releases/RELEASE-<PHIÊN_BẢN>-<YYYY-MM-DD>.md`.

---

# KỊCH BẢN PHÁT HÀNH: PHIÊN BẢN <V_X.Y.Z>

* **Mã phát hành:** `REL-<YYYYMMDD>-<V_X.Y.Z>`
* **Môi trường mục tiêu:** `STAGING_UAT` | `PRODUCTION`
* **Thời gian thực hiện dự kiến:** `YYYY-MM-DD HH:mm` (Khuyến nghị thực hiện ngoài giờ cao điểm)
* **Tech Lead phụ trách:** `<Họ tên>`
* **DevOps / On-call Engineer:** `<Họ tên>`
* **Cam kết thời gian khôi phục tối đa (RTO):** $\le 15\text{ phút}$
* **Cam kết toàn vẹn dữ liệu (RPO):** $0\text{ bản ghi}$

---

## 1. Danh Mục Kiểm Tra Tiền Phát Hành (Pre-Release Checklist)

*Tất cả các điều kiện dưới đây bắt buộc phải đạt trạng thái `PASS` trước khi bắt đầu deploy:*

- [ ] **Automated CI Tests**: 100% Unit test & Integration test (chạy trên `<TEST_DB_OR_SANDBOX>` thật) đã PASS trên nhánh chính.
- [ ] **Contract Validation**: Không có bất kỳ thay đổi phá vỡ (Breaking Changes) nào trên API contracts của `shared_registry.md`.
- [ ] **Database Backup Snapshot**: Đã tạo bản sao lưu CSDL Production gần nhất (Snapshot ID: `<snapshot_id>`).
- [ ] **Database Migration Review**:
  - [ ] Migration chỉ áp dụng mô hình **Expand** (Thêm cột nullable, thêm index `CONCURRENTLY`).
  - [ ] Tuyệt đối không chứa câu lệnh xóa cột (`DROP COLUMN`) hoặc đổi tên cột (`RENAME COLUMN`).
- [ ] **Environment Validation**: Schema cấu hình môi trường (`<ENV_VALIDATION_SCHEMA>`) đã kiểm tra đủ biến môi trường trên server; không thiếu bất kỳ secret nào.
- [ ] **Approver, Holiday & Transfer Readiness Gate**: Đã xác nhận lịch sẵn sàng của người phê duyệt phía khách hàng và đội hỗ trợ xuyên qua kỳ nghỉ lễ / UAT / bảo hành; đã chốt đầu mối DNS cutover và kiểm tra điều kiện gói dịch vụ/extension trước khi chuyển giao môi trường Live.

---

## 2. Danh Mục Công Tắc Khẩn Cấp (Feature Flags & Kill-Switches)

Toàn bộ các tính năng mới trong đợt phát hành này được bảo vệ bởi các cờ điều khiển:

| Mã Cờ (Feature Key) | Mô Tả Tính Năng Chi Phối | Trạng Thái Mặc Định | Phương Thức Gạt Cờ Khẩn Cấp | Thời Gian Tác Động |
|---|---|:---:|---|:---:|
| `<FEAT_FLAG_1>` | `<Mô tả tính năng 1>` | `OFF` (Tắt) | `<ADMIN_TOGGLE_OR_CLI_COMMAND_1>` | $< 5\text{ giây}$ |
| `<FEAT_FLAG_2>` | `<Mô tả tính năng 2>` | `ON` (Bật) | `<ADMIN_TOGGLE_OR_CLI_COMMAND_2>` | $< 5\text{ giây}$ |
| `<KILLSWITCH_KEY>` | `<Tạm dừng tích hợp / tác vụ nền>` | `OFF` | `<ADMIN_TOGGLE_OR_CLI_COMMAND_3>` | $< 2\text{ giây}$ |

---

## 3. Các Bước Triển Khai Tuần Tự (Deployment Steps)

1. **Bước 1: Chạy Migration CSDL (Phần Expand)**:
   ```bash
   npm run db:migrate:up
   ```
   *Kiểm tra:* CSDL cập nhật thành công, không có bảng nào bị khóa.
2. **Bước 2: Triển khai Ứng Dụng (Rolling Update Docker)**:
   ```bash
   docker compose pull app && docker compose up -d app
   ```
3. **Bước 3: Kiểm tra Khởi Động & Probes**:
   - Truy vấn `GET /healthz` $\rightarrow$ Trả về `HTTP 200 Alive`.
   - Truy vấn `GET /readyz` $\rightarrow$ Trả về `HTTP 200 Ready` (DB, Redis, Queue kết nối ổn định).
4. **Bước 4: Bật Dần Feature Flags (Canary Release)**:
   - Bật cờ cho 5% người dùng nội bộ test thử trong 15 phút.
   - Nếu không có lỗi phát sinh $\rightarrow$ Bật cờ 100% cho toàn bộ người dùng.

---

## 4. Kế Hoạch Quay Đầu Khẩn Cấp (Emergency Rollback Runbook)

*Kích hoạt ngay khi: Có lỗi nghiêm trọng làm tăng tỷ lệ HTTP 5xx $> 1\%$ hoặc tiến trình bị crash liên tục.*

### Kịch Bản A: Lỗi Chỉ Nằm Ở Tính Năng Mới (Dưới 10 giây - 0ms Downtime)
1. Gạt Feature Flag của tính năng đó về `OFF`:
   ```bash
   redis-cli SET flag:<feature_key> 0
   ```
2. Hệ thống tự động giáng cấp sang giao diện dự phòng hoặc fallback API mà không cần restart server.

### Kịch Bản B: Lỗi Sập Toàn Hệ Thống (Rollback Code Toàn Diện $\le 5$ phút)
1. **Bước 1**: Kéo lại Docker Image phiên bản ổn định trước đó:
   ```bash
   APP_IMAGE_TAG=<previous_stable_tag> docker compose pull app && APP_IMAGE_TAG=<previous_stable_tag> docker compose up -d app
   ```
2. **Bước 2: CSDL Không Cần Rollback**:
   - Do tuân thủ Rule 10 & 13 (Expand & Contract), CSDL mới hoàn toàn tương thích ngược với code cũ.
3. **Bước 3: Đối soát Giao dịch Dở dang (Post-Rollback Audit)**:
   - Kiểm tra log các giao dịch bị ngắt quãng trong thời gian sự cố.
   - Xử lý các job rơi vào Dead Letter Queue (`dlq_*`).

---

## 5. Chữ Ký Nghiệm Thu Phát Hành (Release Sign-off)

- [ ] **Tech Lead xác nhận**: Quá trình deploy hoàn tất, hệ thống ổn định, RTO/RPO được đảm bảo.  
  *Ký tên:* ________________________ | Giờ hoàn tất: ____________
- [ ] **QA Lead xác nhận**: Đã kiểm tra Smoke Test trên Production thành công.  
  *Ký tên:* ________________________ | Giờ hoàn tất: ____________
