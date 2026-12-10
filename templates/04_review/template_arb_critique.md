# Template Biên Bản Thẩm Định Kiến Trúc Độc Lập (Architecture Review Board - ARB Critique)

> [!CAUTION]
> **CƠ CHẾ CẶP ĐÔI PHẢN BIỆN ĐỘC LẬP (THE DUAL-REVIEW ENGINE: LEAD BA & PRINCIPAL SA)**:
> 1. Để triệt tiêu hoàn toàn góc nhìn phiến diện, Cổng thẩm định ARB bắt buộc phải tách biệt thành **2 Vai trò Phản biện Độc lập**:
>    * **Lead Business Analyst (BA Critic)**: Soi xét toàn diện góc độ **Nghiệp vụ, Luồng người dùng, Quy tắc kinh doanh, và Trải nghiệm hiển thị**.
>    * **Principal Solution Architect (SA Critic)**: Soi xét toàn diện góc độ **Kiến trúc dữ liệu, Hiệu năng, Xung đột đồng thời, Chịu lỗi, và Chi phí hạ tầng**.
> 2. **CẤM TỰ THỎA HIỆP, CẤM HẠ CẤP BLOCKER & TƯ DUY ĐẢO NGƯỢC (INVERSION RED-TEAMING)**:
>    * Cả BA và SA phải trả lời câu hỏi đảo ngược: *"Nếu Dev code đúng nguyên văn bản thiết kế này vào thứ Hai, **3 chỗ đầu tiên sẽ sập logic, rò rỉ scope, hoặc chặn checkout trên Production là chỗ nào?**"*. Mỗi bên phải chỉ ra ít nhất 1–2 `WARNING` hoặc đánh đổi thực chất; cấm tự chấm `5/5`.
>    * **Hard-Veto Law**: Mọi **Platform Impossibility** (tính năng bị nền tảng chặn cứng), **Untested Core Assumption (`[SPIKE_REQUIRED]`)**, hoặc **Mâu thuẫn chéo giữa các Spoke** BẮT BUỘC ghi là **`BLOCKER` và bỏ phiếu `REJECTED`**. Cấm hạ cấp xuống `WARNING` hoặc tự ghi sẵn `RESOLVED` trong cùng lượt phát hiện đầu tiên — nếu có `BLOCKER`, phải ghi nhận Vòng 1 `REJECTED`, sửa tài liệu gốc, rồi mới duyệt Vòng 2 `APPROVED`.
> 3. **QUY TẮC ĐỒNG THUẬN BẮT BUỘC (DUAL SIGN-OFF)**: Dự án CHỈ ĐƯỢC PHÊ DUYỆT khi **CẢ HAI BÊN ĐỒNG Ý (`BA == APPROVED && SA == APPROVED`)**. Bất kỳ bên nào bỏ phiếu `REJECTED` (VETO) thì Blueprint đều phải quay lại chỉnh sửa.

---

# BIÊN BẢN THẨM ĐỊNH ARB CHÍNH THỨC (ARB EVALUATION REPORT)

*Tên dự án:* `<TÊN_DỰ_ÁN>`  
*Hình thái:* `[ Greenfield (Mới 100%) / In-Place Rebuild (Trên Store/Hệ thống đang chạy) / Brownfield Migration ]`  
*Tech Stack đề xuất:* `<FE / BE / DB / Queue / Cache>`  
*Thời điểm thẩm định:* `<YYYY-MM-DD HH:mm>`  

| Vai trò Thẩm định | Danh xưng / Chuyên gia phụ trách | Quyết định Thẩm định (Verdict) |
|---|---|:---:|
| **1. Lead Business Analyst (BA Critic)** | *Đại diện Nghiệp vụ & Khách hàng* | **[ APPROVED / REJECTED ]** |
| **2. Principal Solution Architect (SA Critic)** | *Đại diện Kỹ thuật & Hạ tầng* | **[ APPROVED / REJECTED ]** |
| **KẾT LUẬN CHUNG CỦA HỘI ĐỒNG ARB** | *Điều kiện đồng thuận bắt buộc* | **[ APPROVED / REJECTED ]** |

---

## PHẦN A: BẢN THẨM ĐỊNH NGHIỆP VỤ & TRẢI NGHIỆM (LEAD BA CRITIQUE)
*Trọng tâm: Bảo vệ bài toán kinh doanh, quyền lợi người dùng và tính toàn vẹn của quy tắc nghiệp vụ.*

### A.1. Đối Soát Yêu Cầu & Ranh Giới Nghiệp Vụ (Requirements & Scope Audit)
* [ ] **100% Yêu cầu trong Brief & Câu trả lời Q&A** đã được mô hình hóa thành chức năng, không bị rơi rụng.
* [ ] **Chống tính năng tự chế (Zero Hallucinated Scope)**: Không có tính năng nào trong Blueprint bị AI "vẽ rắn thêm chân" ngoài nhu cầu của khách hàng hoặc thiết kế UI đã duyệt (Figma `PROTOTYPE`/`DESIGN`, Mockup, Prototype).
* [ ] **Tự kiểm chứng & Khả thi Non-Tech**: Mọi thông số kỹ thuật có thể kiểm chứng công khai đã được tự xác minh (`WITH TEAM`), không đẩy thao tác lặp tay $\ge 10$ items hay quy tắc kỹ thuật sang khách hàng non-tech, và không nhầm `In-Place Rebuild` thành `Data Migration`.
* *Nhận xét của BA:* `[Đánh giá độ khớp nghiệp vụ / Danh sách tính năng bị sót hoặc bị thừa]`

### A.2. Luồng Người Dùng & Tình Huống Nghiệp Vụ Biên (User Journeys & Business Edge Cases)
* [ ] **Vòng đời Thực thể (State Machine)**: Trạng thái của các Thực thể cốt lõi (Tài nguyên / Giao dịch / Tài khoản / Phiên làm việc) có đầy đủ các nhánh chuyển trạng thái thực tế không (Khởi tạo, Xác thực/Phê duyệt, Thực thi, Hoàn tất, Hủy bỏ/Hết hạn TTL, Thất bại & Hoàn tác)?
* [ ] **Không có ngõ cụt nghiệp vụ (Zero Dead-ends)**: Khi giao dịch hoặc thao tác thất bại, người dùng luôn được hướng dẫn hành động tiếp theo, không bị kẹt ở màn hình chết.
* [ ] **Phân quyền Phân vai (Actor Policies)**: Các vai trò người dùng (End-Users, Operators, Managers, System Admins, External API Consumers) có được phân định rành mạch, không bị hổng quyền hoặc chồng chéo nghiệp vụ?
* *Nhận xét của BA:* `[Chỉ ra các ca nghiệp vụ biên chưa được xử lý trong State Machine]`

### A.3. Đặc Tả Màn Hình, Khớp Thiết Kế UI & Ngôn Ngữ Hiển Thị (Screen Specs & UX Copywriting)
* [ ] **Độ phủ màn hình & Nhãn OOTB tường minh**: Đầy đủ màn hình cho cả người dùng cuối và cổng quản trị (Backoffice/Admin); màn hình nào không có bản thiết kế UI riêng phải ghi rõ `Chưa có thiết kế — Dùng OOTB` (không để `—` mơ hồ).
* [ ] **Khớp Thiết Kế UI Đã Duyệt (`Approved UI Design Precedence`)**: Trạng thái hiển thị mặc định khớp 1-1 với thiết kế UI đã duyệt (Figma / Mockup / Prototype); các tính năng dự phòng nằm ngoài màn hình đã duyệt được đặt `default: false`.
* [ ] **Từ điển thông báo người dùng (Copywriting Dictionary)**: Câu chữ tự nhiên, lịch sự, dễ hiểu, không lộ mã lỗi kỹ thuật thô (*"Null pointer", "500 Internal Error", "Database timeout"*).
* *Nhận xét của BA:* `[Đánh giá tính thân thiện của câu chữ, độ khớp thiết kế UI và tính đầy đủ của trường nhập liệu]`

*Điểm đánh giá của Lead BA (Thang điểm 1 - 5):* `[ X.X / 5.0 ]`  
*Kết luận của Lead BA:* **[ APPROVED / REJECTED ]**

---

## PHẦN B: BẢN THẨM ĐỊNH KỸ THUẬT & HẠ TẦNG (PRINCIPAL SA CRITIQUE)
*Trọng tâm: Bảo vệ tính chịu tải, an toàn dữ liệu, phòng thủ xung đột, khả năng phục hồi sự cố và chi phí hạ tầng.*

### B.1. Mô Hình Dữ Liệu, Tính Khả Thi Nền Tảng & Toàn Vẹn (`Profile A` vs `Profile B/C`)
*(Chọn khối kiểm tra đúng Profile dự án — dùng cả 2 nếu là `Profile C Hybrid`:)*
* **Nếu Profile A (Backend / DB):**
  * [ ] DDL SQL chuẩn Production, đủ kiểu dữ liệu, FK, Index theo ESR, không viết dở dang/`...`, tuân thủ **Snapshot dữ liệu giao dịch**.
  * [ ] Brownfield có **ACL** + **Expand & Contract**, không DDL khóa bảng/xóa cột sống.
* **Nếu Profile B / C (Storefront / Block CMS / SaaS-Hosted):**
  * [ ] **Platform Feasibility & Epistemic Audit**: 0% giả định kỹ thuật mang nhãn `[ASSUMED]`; mọi điểm chạm giới hạn nền tảng (Multi-currency/Payment Gateway, URL redirects, Form routing, Notification templates) đều `[VERIFIED]` hoặc đã tách thành `SPIKE-01` P0 (chưa `ACCEPTED` ADR). *(Nếu dùng Shopify, đối chiếu thêm [SHOPIFY_PLAYBOOK.md §4](../../adapters/shopify/SHOPIFY_PLAYBOOK.md#4-shopify-hard-veto-constraints--platform-gotchas-chặn-từ-cổng-arb)).*
  * [ ] **Brownfield Insertion & Blast-Radius Audit**: Đã grep đủ 100% callers/consumers của component/template định sửa, có guard chống rò rỉ ra modal/trang ngoài scope, đã xử lý xung đột middleware/JS listener cũ và xác nhận cơ chế sync vs async/form POST thật.
  * [ ] **Variant / Metadata & Dynamic Payload Parity**: Nếu dùng thực thể tổng hợp hoặc Metadata/Custom Fields, đã khóa đủ các bề mặt đi vòng (Quick-action, Drawer/Modal swap, Search/Facets, SEO JSON-LD, Express Checkout) và kiểm tra API động trả đủ dữ liệu cần thiết mà không cần F5.
* *Nhận xét của SA:* `[Đánh giá DDL / Data Map / Rủi ro nền tảng & Blast Radius]`

### B.2. Thử Thách Đua Lệnh & Điều Kiện Biên Runtime (`Concurrency & Runtime Trace`)
* **Kịch bản đập phá (Profile A):** Hàng trăm yêu cầu đồng thời tranh chấp 1 tài nguyên giới hạn trong 100ms.
  * [ ] Redis Lua / `SELECT FOR UPDATE` / Optimistic lock `version` + Lock Ordering rule chống Deadlock.
* **Kịch bản đập phá (Profile B/C):** Click dồn dập thao tác mutation/qty rồi bấm `Checkout`/`Submit` ngay lập tức, thêm item động từ tích hợp bên thứ 3 không reload trang, hoặc trên Mobile Touch (`iOS Safari`/`Android Chrome`) nhập form rồi bấm nút cross-origin wallet/checkout iframe.
  * [ ] State Bus debounce + rollback khi `422`, **khóa CTA `Checkout`/`Submit` khi `pendingMutations > 0`**, đồng bộ state không cần F5, input mobile `font-size >= 16px` (chống iOS auto-zoom), và lưu thay đổi sớm trước khi mở native/cross-origin sheet.
* *Nhận xét của SA:* `[Đánh giá khóa đồng thời / Mobile runtime edge cases]`

### B.3. Thử Thách Bên Thứ Ba Chết & An Toàn Môi Trường Dùng Chung (`Resilience & Rollout`)
* **Kịch bản đập phá**: Đối tác (Payment/ERP/3PL/SaaS App) sập/HTTP 504 liên tục 2h, hoặc thay đổi cấu hình dùng chung ảnh hưởng ngay lên traffic Production thật.
  * [ ] **Profile A/C Backend**: Circuit Breaker, Exponential Backoff + Jitter, Idempotency-Key, Reconciliation Job / DLQ.
  * [ ] **Shared Production / SaaS Rollout**: Có chiến lược 3 pha (**Dark-Launch / Shadow Mode** mà không phá trải nghiệm Live $\rightarrow$ **Atomic Cutover** $\rightarrow$ **Rollback < 5 phút**); cấm mọi thao tác thử nghiệm phá hủy trên Production (bật test/bogus gateway, DDL khóa bảng).
* *Nhận xét của SA:* `[Đánh giá khả năng sống sót & An toàn Staging vs Live]`

### B.4. Cân Xứng WBS, Chi Phí (TCO) & Kỷ Luật Chia Task (`Budget & Slicing Check`)
* [ ] **WBS 2 Tuyến & TCO**: Tách rạch ròi Man-Days kỹ thuật vs External Lead Time; kiến trúc tương xứng quy mô, không over-engineering.
* [ ] **Project Dev Cap & Vertical Slice**: Không nén quá 2 màn hình độc lập vào 1 task hoặc vượt trần `budget.devCapPct` đã cấu hình theo dự án (mặc định `80%` nếu chưa cấu hình) mà không có Waiver; có đủ task `P0` cho `SPIKE` (nếu có) và CI/DX guardrails.
* *Nhận xét của SA:* `[Đánh giá tính khả thi tiến độ, ET Bottom-Up và TCO]`

*3 Điểm Đứt Gãy Nguy Hiểm Nhất Nếu Code Ngay Thứ Hai (Inversion Check):*
1. `<Rủi ro 1>`
2. `<Rủi ro 2>`
3. `<Rủi ro 3>`

*Điểm đánh giá của Principal SA (Thang điểm 1 - 5):* `[ X.X / 5.0 ]`  
*Kết luận của Principal SA:* **[ APPROVED / REJECTED ]**

---

## PHẦN C: TỔNG HỢP ĐIỂM CHẶN & CHỮ KÝ PHÊ DUYỆT ĐỒNG THUẬN (DUAL SIGN-OFF)

### C.1. Danh Mục Điểm Chặn Cần Khắc Phục (Actionable Remediation Log)
Bắt buộc phải khắc phục triệt để các mục `BLOCKER` trước khi được phép ký duyệt:

| # | Bên Phát Hiện (BA / SA) | Mức Độ | Hạng Mục Cần Sửa Chữa | Vị Trí Trong Blueprint | Giải Pháp Yêu Cầu | Trạng Thái |
|:---:|:---:|:---:|---|---|---|:---:|
| 1 | `[BA / SA]` | **BLOCKER** | `<Mô tả lỗ hổng nghiệp vụ hoặc rủi ro kỹ thuật>` | `Chương X.X` | `<Hành động sửa cụ thể>` | `[PENDING / RESOLVED]` |
| 2 | `[BA / SA]` | **WARNING** | `<Cảnh báo đánh đổi hoặc lưu ý vận hành>` | `Chương Y.Y` | `<Phương án giảm thiểu>` | `[PENDING / RESOLVED]` |

---

### C.2. Chữ Ký Phê Duyệt Đồng Thuận (The Dual Sign-Off)

* [ ] **Xác nhận của Lead BA**: Bản thiết kế đã giải quyết đúng 100% bài toán kinh doanh của Brief/Q&A, State Machine không ngõ cụt, và trải nghiệm hiển thị thân thiện.
* [ ] **Xác nhận của Principal SA**: Bản thiết kế bảo đảm an toàn dữ liệu, chống xung đột tải cao, có cơ chế tự phục hồi khi bên thứ ba sập, và chi phí hạ tầng cân xứng.
* [ ] **Toàn bộ các lỗi BLOCKER** của cả hai bên đã được chỉnh sửa hoàn tất trong `00_master_architecture.md` / `domains/*.md` *(hoặc `03_blueprint.md` với Tier 1)*.

**QUYẾT ĐỊNH CUỐI CÙNG CỦA HỘI ĐỒNG ARB:**  
`[   ] PHÊ DUYỆT ĐỒNG THUẬN (BOTH APPROVED) — ĐỦ ĐIỀU KIỆN CHUYỂN SANG PHA 4 PHÂN RÃ TASK THI CÔNG.`  
`[   ] TỪ CHỐI BỞI LEAD BA (VETOED BY BA) — YÊU CẦU SỬA ĐỔI LỖ HỔNG NGHIỆP VỤ / USER JOURNEY.`  
`[   ] TỪ CHỐI BỞI PRINCIPAL SA (VETOED BY SA) — YÊU CẦU SỬA ĐỔI KIẾN TRÚC DỮ LIỆU / KHẢ NĂNG CHỊU TẢI.`  
`[   ] TỪ CHỐI BỞI CẢ HAI (REJECTED BY BOTH) — YÊU CẦU TÁI THIẾT KẾ TOÀN DIỆN.`
