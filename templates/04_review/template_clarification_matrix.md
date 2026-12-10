# Template: Ma Trận Làm Rõ Biên Hệ Thống (`Inbound Clarification Matrix` — Bước CLARIFY)

> **VAI TRÒ TRONG QUY TRÌNH (BƯỚC 2 — CLARIFY)**:
> * Bắt buộc thực thi tại **Chặng 1**, ngay sau khi bóc nháp `01_spec.md` (hoặc ngay khi nhận Brief sơ bộ thiếu NFRs sống còn) và **TRƯỚC KHI đóng Gate 1** để chuyển sang thiết kế kiến trúc (`00_master_architecture.md`).
> * **Nguyên tắc Zero-Assumption on Sand & Self-Verifiable First**:
>   1. Mọi thông số kỹ thuật có thể tự kiểm chứng từ repo cũ, live URL, thiết kế UI đã duyệt (Figma `PROTOTYPE`/`DESIGN` / Mockup / Prototype), hoặc nền tảng có sẵn **BẮT BUỘC tự kiểm chứng trước (`WITH TEAM`)** — tuyệt đối không đẩy câu hỏi kỹ thuật sang khách hàng.
>   2. Không tự bịa QPS, SLA, edge cases hay cơ chế tài chính/tồn kho khi Brief không nói rõ.
>   3. Phân loại rạch ròi **`[Blocking]`** (bắt buộc chốt trước khi vẽ kiến trúc) vs **`[Non-blocking]`** (đề xuất giá trị `Provisional` mặc định an toàn để không làm tắc tiến độ, đồng thời bảo vệ phạm vi khỏi scope creep).

---

# Inbound Clarification Matrix — `<TÊN_DỰ_ÁN>`

*Phiên bản:* `1.0` | *Ngày lập:* `<YYYY-MM-DD>` | *Liên kết Spec:* `01_spec.md` | *Sổ Open Items:* `docs/tracking/open_items.md`

---

## 1. TỰ KIỂM CHỨNG TRƯỚC KHI HỎI (`SELF-VERIFIABLE FIRST AUDIT`)

*(Liệt kê các thông tin Tech Lead / AI đã tự kiểm tra trực tiếp từ Live Site, Thiết kế UI đã duyệt — Figma/Mockup/Prototype, Repo/SQL dump, hoặc Platform docs — không hỏi lại khách hàng.)*

| # | Nguồn đã kiểm chứng | Công cụ / Bằng chứng | Kết quả xác nhận | Ghi chú phạm vi |
|:---:|---|---|---|---|
| 1 | `<vd: Thiết kế UI đã duyệt (Figma / Mockup / Prototype)>` | [figma_extract.py](../../scripts/figma_extract.py) `scan` *(hoặc đọc file mockup)* | `<vd: Đã chốt N màn hình, tỷ lệ khung hình, design tokens>` | `[Design Confirmed]` |
| 2 | `<vd: Live URL / App cũ>` | [audit_live_site.py](../../scripts/audit_live_site.py) *(hoặc stack adapter nếu dùng SaaS)* | `<vd: Đang chạy GTM/GA4/SSL, cấu hình runtime hiện hành>` | `[VERIFIED]` |
| 3 | `<vd: Brownfield Callers & Legacy Handlers>` | Grep callers/consumers, middleware/JS listeners & CI secrets | `<vd: Liệt kê 100% file gọi module/component X; kiểm tra listener/route cũ; 0 hardcoded token>` | `[VERIFIED]` |
| 4 | `<vd: Data Schema / Catalog Distribution>` | Đọc SQL migrations/ORM *(hoặc script thống kê danh mục)* | `<vd: Phân bố NULL/orphan records hoặc biến thể/options thực tế>` | `[VERIFIED]` |

---

## 2. MA TRẬN CÂU HỎI LÀM RÕ BIÊN (`5 CHIỀU BIÊN BẮT BUỘC`)

*(AI Tech Lead tự rà soát toàn bộ 5 chiều dưới đây đối chiếu với Brief & `01_spec.md`. Nếu chiều nào đã rõ 100% trong Brief/Thiết kế UI thì ghi `Đã rõ — Tham chiếu <Section/BR-xx>`; chỉ liệt kê các điểm còn mơ hồ thực sự — cấm bịa câu hỏi hình thức.)*

| Mã | Chiều biên hệ thống | Điểm mơ hồ / Câu hỏi làm rõ cụ thể | Mức độ | Ảnh hưởng nếu chưa chốt (Impact) | Giả định đề xuất (`Provisional Default`) | Chủ sở hữu | Trạng thái | Mã `OI-NN` |
|:---:|---|---|:---:|---|---|---|:---:|:---:|
| `CL-01` | **1. Tải trọng & Hiệu năng** *(CCU, QPS, Peak burst, SLA P95)* | `<vd: Lưu lượng đồng thời (CCU) lúc cao điểm / throughput tối đa bao nhiêu req/s?>` | `[Blocking]` | `<Ảnh hưởng trực tiếp chọn DB/Queue/Cache & chi phí hạ tầng>` | `<Chưa thể giả định — chờ xác nhận>` | `<Client PM>` | `WITH CLIENT` | `OI-01` |
| `CL-02` | **2. Dữ liệu & Lưu trữ** *(Volume, Retention, Snapshot, Currency/TZ)* | `<vd: Dữ liệu lịch sử cần giữ bao lâu, có đa tiền tệ không?>` | `[Non-blocking]` | `<Ảnh hưởng schema lưu trữ & báo cáo đối soát>` | `Provisional: Lưu trữ vĩnh viễn + Snapshot giá, 1 Base Currency` | `<Client PM>` | `WITH CLIENT` | `OI-02` |
| `CL-03` | **3. Tình huống ngoại lệ & Biên nghiệp vụ** *(Cancel, Refund, Timeout, Retry, Concurrency)* | `<vd: Khi hủy đơn sau thanh toán hoặc hết TTL giữ slot thì hoàn tiền tự động hay duyệt tay?>` | `[Blocking]` | `<Chặn chốt State Machine & API hoàn tác>` | `Provisional: Tự động nhả slot khi hết TTL; hoàn tiền duyệt tay` | `<Client PM>` | `WITH CLIENT` | `OI-03` |
| `CL-04` | **4. Hạ tầng, Chi phí & Bên thứ ba** *(Budget TCO, Rate Limit, Webhook, Sandbox)* | `<vd: Đối tác có hỗ trợ Webhook HMAC và Sandbox test trước Go-Live không?>` | `[Non-blocking]` | `<Chặn kiểm thử E2E tích hợp nếu thiếu Sandbox>` | `Provisional: Có Sandbox + fallback polling reconciliation` | `<Tech Lead>` | `WITH TEAM` | `OI-04` |
| `CL-05` | **5. Bảo mật, Phân quyền & Phạm vi OOTB** *(Actors, PII, Compliance, OOTB vs Custom)* | `<vd: Dữ liệu PII có cần mã hóa cấp cột hoặc ẩn log theo quy định nội bộ không?>` | `[Non-blocking]` | `<Ảnh hưởng audit log & compliance pháp lý>` | `Provisional: Che giấu PII trên log + RBAC theo 01_spec.md` | `<Tech Lead>` | `WITH TEAM` | `OI-05` |

---

## 3. QUYẾT ĐỊNH CỔNG CLARIFY (GATE 1 READINESS & STATE SYNC)

* **Số lượng mục `[Blocking]` chưa có câu trả lời:** `<N>`
  * Nếu `N > 0`: **DỪNG CHẶN (`GIGO BRAKE ACTIVE`)** — Gửi danh sách `[Blocking]` (`WITH CLIENT` / `WITH TEAM`) để chốt trước khi thiết kế `00_master_architecture.md` / `03_blueprint.md`, trừ khi Project Lead/Client xác nhận bằng văn bản cho phép chạy theo `Provisional Default` (và đánh dấu các mục chạm giới hạn kỹ thuật nền tảng thành `SPIKE-01` P0).
  * Nếu `N = 0` *(hoặc đã được duyệt `Provisional Default`)*: **ĐỦ ĐIỀU KIỆN ĐÓNG GATE 1 (`GATE 1 PASSED`)** — **BẮT BUỘC cập nhật đồng bộ ngay trong cùng lượt**: (1) Đổi trạng thái mục §3 này thành `GATE 1 PASSED`, (2) Cập nhật cột Trạng thái tại §2 và bảng `Open Items` trong `01_spec.md` / `docs/tracking/open_items.md` (ghi rõ ngày, nguồn duyệt & trạng thái `DECIDED` hoặc `PROVISIONAL CONFIRMED`) để tuyệt đối không còn trạng thái `GIGO BRAKE ACTIVE` hay `OPEN` mâu thuẫn nhau.
