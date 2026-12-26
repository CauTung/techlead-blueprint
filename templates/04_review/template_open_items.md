# Template: Open Items Register (`tracking/open_items.md`)

> **ÁP DỤNG THEO QUY MÔ (COMPLEXITY TIERING)**:
> * **Tier 1 (< 20 Man-Days)**: Không cần tạo file riêng cồng kềnh — giữ 1 bảng `Open Items (OI-NN)` rút gọn ngay cuối `01_spec.md` (hoặc 1 file gọn).
> * **Tier 2 & Tier 3 (≥ 20 Man-Days)**: Bắt buộc khởi tạo tại `docs/tracking/open_items.md` làm **nguồn đăng ký duy nhất (Single Home)** cho mọi điểm chưa chốt xuyên suốt từ Design → Dev → QA → UAT.

---

# Open Items Register — <TÊN_DỰ_ÁN>

*Cập nhật lần cuối: `YYYY-MM-DD`*

**Quy ước Trạng thái (Ownership Status)**:
* `WITH CLIENT`: Đang chờ khách hàng quyết định, ký duyệt hoặc cung cấp tài sản/dữ liệu kinh doanh.
* `WITH PARTNER`: *(Dự án đa bên)* Đang chờ đối tác triển khai / tích hợp bên ngoài cung cấp đầu vào kỹ thuật, xác nhận ranh giới sở hữu hoặc mã đồng bộ.
* `WITH TEAM`: Đội ngũ kỹ thuật nội bộ (Tech Lead / BA / Dev) giữ hành động tiếp theo (spike, đề xuất phương án, sửa bug).
* `DECIDED`: Đã chốt. Ghi rõ ngày, nội dung quyết định và kênh xác nhận (`Written` hoặc `Verbal — written confirmation pending`), sau đó chuyển dòng xuống mục [Decided](#4-decided--đã-chốt-lịch-sử-quyết-định-mở).

**Quy tắc Sắt (Iron Rules)**:
1. **ID `OI-NN` bất biến** *(dự án đa bên có thể phân nhóm `OI-C01` cho Client, `OI-P01` cho Partner)*: Không bao giờ đánh số lại hoặc tái sử dụng mã đã dùng. Nếu là mâu thuẫn trực tiếp giữa các tài liệu đã ban hành (SOW ↔ BID ↔ Tracker ↔ Codebase), tách riêng sang [template_scope_conflicts.md](./template_scope_conflicts.md) (`CF-NN`).
2. **One Home Per Fact**: Các tài liệu khác (`01_spec.md`, `00_master_architecture.md`, `domains/*.md`, `screens`) **cấm viết lại câu hỏi dài dòng**. Chỉ ghi hành vi tạm thời và trích dẫn ID:
   `Provisional: <hành vi tạm thời đang áp dụng> (OI-NN).`
3. **Đồng bộ toàn tuyến khi đóng**: Khi một `OI-NN` chuyển sang `DECIDED`, bắt buộc cập nhật đồng thời Hub, Spokes (`domains/*.md`) và trạng thái `Readiness` (`DRAFT (OI-NN)` → `READY`) trong file task liên quan ở cùng một lần sửa (kiểm tra bằng `verify_backlog.py --check-sync`).
4. **Testing / QA Gate**: Khi viết hoặc chạy test case mà gặp mục đang gắn `(OI-NN)`, QA/AI Testing Agent bắt buộc đánh dấu `NEEDS_CLARIFICATION (OI-NN)` — **tuyệt đối không tự đoán kết quả kỳ vọng**.

---

## 1. Blockers — Không thể hoàn thiện build hoặc Go-Live nếu chưa chốt

| ID | Hạng mục cần làm rõ (Item) | Ảnh hưởng nếu chưa chốt (Impact) | Người chịu trách nhiệm (Owner) | Điều kiện hoàn tất (Done When) | Trạng thái (Status) | Tài liệu liên quan (Refs) |
|---|---|---|---|---|---|---|
| `OI-01` | `<Mô tả chính xác khoảng trống/xung đột kỹ thuật hoặc nghiệp vụ>` | `<Chặn task/mốc nào, rủi ro Go-Live/chi phí>` | `<Client PM / Tech Lead>` | `<Văn bản xác nhận hoặc bằng chứng máy kiểm tra được>` | `WITH CLIENT` | `01_spec.md`, `ADR-0001` |

---

## 2. Decisions Open — Cần chốt để khóa hành vi & phạm vi

| ID | Hạng mục cần làm rõ (Item) | Ảnh hưởng nếu chưa chốt (Impact) | Người chịu trách nhiệm (Owner) | Điều kiện hoàn tất (Done When) | Trạng thái (Status) | Tài liệu liên quan (Refs) |
|---|---|---|---|---|---|---|
| `OI-02` | `<Ví dụ: Chốt cơ chế xác thực tra cứu đơn vãng lai: email+mã đơn hay OTP; tạm dùng email+mã đơn>` | `<Nếu đổi sau khi build sẽ phát sinh rework Xh>` | `<Client PM>` | `<Email/Ticket xác nhận bằng văn bản>` | `WITH CLIENT` | `BR-OR-09`, `SCR-04` |

---

## 3. QA & Delivery Open Items — Lệch thực thi / Nợ kiểm chứng trước bàn giao

| ID | Hạng mục cần làm rõ (Item) | Ảnh hưởng nếu chưa chốt (Impact) | Người chịu trách nhiệm (Owner) | Điều kiện hoàn tất (Done When) | Trạng thái (Status) | Tài liệu liên quan (Refs) |
|---|---|---|---|---|---|---|
| `OI-03` | `<Ví dụ: Endpoint X chưa chặn session cross-user; cần bổ sung negative test>` | `<Chặn QA sign-off cho nhóm Security>` | `<Tech Lead>` | `<PR merged + negative tests pass>` | `WITH TEAM` | `TASK-01`, `QR-SC-06` |

---

## 4. Decided — Đã chốt (Lịch sử quyết định mở)

| ID | Quyết định đã chốt (Decision) | Ngày & Nguồn chứng cứ (Date, Channel & Provenance) |
|---|---|---|
| `OI-00` | `<Tóm tắt quyết định cuối cùng>` | `YYYY-MM-DD` — `<Ticket / Meeting / Email>` (`Written` / `Verbal — written confirmation pending`) — [ADR-0001](../architecture/decisions/ADR-0001-<slug>.md) |
